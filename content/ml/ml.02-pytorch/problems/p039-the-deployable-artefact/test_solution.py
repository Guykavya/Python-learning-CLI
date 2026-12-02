import numpy as np
import pytest
import torch

from solution import Predictor, SmallCNN, save_artifact

CFG = {"channels": (8, 16), "n_classes": 10, "dropout": 0.2}
MEAN, STD = 0.30, 0.38


def trained_ish_model(seed=0):
    """A SmallCNN with non-trivial batch-norm statistics (a few forward passes in train mode), then left in TRAIN mode."""
    torch.manual_seed(seed)
    m = SmallCNN(**CFG)
    with torch.no_grad():
        for _ in range(3):
            m(torch.randn(64, 1, 8, 8) * 1.5 + 0.2)
    return m.train()


def raw_images(n=12, seed=0):
    return np.random.default_rng(seed).integers(0, 17, (n, 8, 8)).astype(np.uint8)


def expected(model, images):
    x = torch.tensor(((images.astype(float) / 16.0 - MEAN) / STD)[:, None], dtype=torch.float32)
    model.eval()
    with torch.no_grad():
        p = torch.softmax(model(x), 1)
    return p.argmax(1).numpy(), p.max(1).values.numpy()


def test_file_is_safe_and_complete(tmp_path):
    path = tmp_path / "a.pt"
    save_artifact(trained_ish_model(), CFG, MEAN, STD, path)
    try:
        a = torch.load(path, weights_only=True)
    except Exception as e:
        pytest.fail(f"torch.load(path, weights_only=True) failed ({type(e).__name__}): save a dict of the state_dict, the config dict "
                    "and the mean/std as plain floats, never the model object.")
    assert isinstance(a, dict), "the artefact should be one dict."
    floats = [v for v in a.values() if isinstance(v, float)]
    assert any(abs(v - MEAN) < 1e-12 for v in floats) and any(abs(v - STD) < 1e-12 for v in floats), (
        "the artefact must hold the training mean and std as floats: the Predictor needs them to prepare raw inputs.")


def test_round_trip_predictions_match(tmp_path):
    model = trained_ish_model(1)
    path = tmp_path / "a.pt"
    save_artifact(model, CFG, MEAN, STD, path)
    pred = Predictor.load(path)
    imgs = raw_images(12, 1)
    cls, conf = pred.predict(imgs)
    want_cls, want_conf = expected(model, imgs)
    assert isinstance(cls, np.ndarray) and isinstance(conf, np.ndarray), "predict returns two NumPy arrays (.numpy())."
    assert cls.shape == (12,) and conf.shape == (12,), f"12 images give 12 classes and 12 confidences, got {cls.shape}, {conf.shape}."
    assert np.array_equal(cls, want_cls) and np.allclose(conf, want_conf, atol=1e-6), (
        "the reloaded Predictor disagrees with the original model: normalise with (pixels / 16 - mean) / std, add the channel "
        "dimension (N, 1, 8, 8), use eval mode (dropout off, batch-norm running statistics) and softmax for the confidence.")
    assert ((conf > 0) & (conf <= 1)).all(), "confidences are softmax probabilities in (0, 1]."


def test_in_memory_predictor_uses_eval_mode():
    model = trained_ish_model(2)
    p = Predictor(model, MEAN, STD)
    imgs = raw_images(6, 2)
    a, b = p.predict(imgs), p.predict(imgs)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1]), (
        "two predictions of the same images differ: the Predictor must put the model in eval mode (dropout is random in train mode).")
    assert np.array_equal(a[0], expected(model, imgs)[0]), "Predictor(model, mean, std).predict must match the model on normalised input."


def test_single_image_and_lists(tmp_path):
    p = Predictor(trained_ish_model(3), MEAN, STD)
    img = raw_images(1, 3)[0]
    cls, conf = p.predict(img)
    assert cls.shape == (1,) and conf.shape == (1,), f"one (8, 8) image gives arrays of length 1, got {cls.shape}."
    cls2, _ = p.predict(img.tolist())
    assert np.array_equal(cls, cls2), "a nested Python list must work like the array: start with np.asarray(images, dtype=float)."


@pytest.mark.parametrize("bad", [np.zeros((7, 7)), np.zeros((2, 8, 9)), np.zeros((3, 64)), np.full((8, 8), 99.0),
                                 np.full((8, 8), -1.0), np.full((8, 8), np.nan), np.zeros((1, 1, 8, 8))])
def test_bad_input_raises_valueerror(bad):
    p = Predictor(trained_ish_model(4), MEAN, STD)
    with pytest.raises(ValueError):
        p.predict(bad)
