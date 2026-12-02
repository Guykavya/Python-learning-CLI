import math
from pathlib import Path

import numpy as np
import pytest
import torch
from torch import nn

import solution as ic

RAW = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_RAW, Y_RAW = RAW["X"], RAW["y"]                      # uint8 (1797, 64) pixels 0..16 and labels 0..9
DATA = ic.load_data(X_RAW, Y_RAW, seed=0)


def small_model(seed=0):
    torch.manual_seed(seed)
    return ic.SmallCNN((8, 16), dropout=0.2)


# ---------------------------------------------------------------- data

def test_splits_cover_everything_once_and_are_stratified():
    idx = DATA["index"]
    tr, va, te = (set(np.asarray(idx[k]).tolist()) for k in ("train", "val", "test"))
    assert not (tr & va) and not (tr & te) and not (va & te), "an example appears in two splits: the splits must be disjoint."
    assert tr | va | te == set(range(len(Y_RAW))), "every example must land in exactly one split."
    assert abs(len(te) - 0.25 * len(Y_RAW)) <= 10, f"test should be about 25% of {len(Y_RAW)}, got {len(te)}."
    for c in range(10):
        n_c = int((Y_RAW == c).sum())
        in_test = int((Y_RAW[sorted(te)] == c).sum())
        assert abs(in_test - 0.25 * n_c) <= 1.0, f"class {c}: {in_test} of {n_c} in test; a stratified split puts 25% of EVERY class there."
    for k in ("train", "val", "test"):
        X, y = DATA[k]
        assert tuple(X.shape[1:]) == (1, 8, 8) and X.dtype == torch.float32, f"DATA['{k}'][0] must be float32 (N, 1, 8, 8) images."
        assert y.dtype == torch.long and len(y) == len(X), f"DATA['{k}'][1] must be a long label tensor of the same length."
        assert torch.equal(y, torch.tensor(Y_RAW[np.asarray(idx[k])], dtype=torch.long)), f"labels of '{k}' must follow DATA['index']['{k}']."


def test_normalisation_uses_training_statistics_only():
    tr = DATA["train"][0]
    assert abs(tr.mean().item()) < 1e-4 and abs(tr.std(unbiased=False).item() - 1) < 1e-3, (
        "training images must be standardised exactly: (pixels/16 - mean) / std with ONE scalar mean and std of the training pixels.")
    mean, std = DATA["mean"], DATA["std"]
    raw_train = X_RAW[np.asarray(DATA["index"]["train"])] / 16.0
    assert abs(mean - raw_train.mean()) < 1e-9 and abs(std - raw_train.std()) < 1e-9, (
        "DATA['mean'] and DATA['std'] must be computed from the TRAINING pixels (scaled to [0, 1]) only.")
    raw_test = X_RAW[np.asarray(DATA["index"]["test"])] / 16.0
    want = torch.tensor(((raw_test - mean) / std).reshape(-1, 1, 8, 8), dtype=torch.float32)
    assert torch.allclose(DATA["test"][0], want, atol=1e-5), (
        "test images must be normalised with the TRAINING mean and std, not with their own statistics (that would leak and shift them).")


def test_augmentation_applies_only_when_asked():
    x, y = DATA["train"]
    plain = ic.ImageDataset(x, y, augment=False)
    assert torch.equal(plain[0][0], x[0]) and torch.equal(plain[0][0], plain[0][0]), "augment=False returns the image unchanged."
    aug = ic.ImageDataset(x, y, augment=True, seed=3)
    assert any(not torch.equal(aug[i][0], x[i]) for i in range(30)), "augment=True should shift (roll) some fetched images."


# ---------------------------------------------------------------- model sanity (chapter 11.3)

def test_output_shape_and_every_parameter_gets_a_gradient():
    m = small_model()
    assert tuple(m(torch.randn(5, 1, 8, 8)).shape) == (5, 10), "the model maps (N, 1, 8, 8) to (N, 10) logits."
    nn.CrossEntropyLoss()(m(DATA["train"][0][:16]), DATA["train"][1][:16]).backward()
    dead = [n for n, p in m.named_parameters() if p.grad is None or p.grad.abs().sum() == 0]
    assert not dead, f"parameters with no or zero gradient: {dead}. Something cuts them off from the loss."


def test_initial_loss_near_ln_10():
    m = small_model().eval()
    with torch.no_grad():
        loss = nn.CrossEntropyLoss()(m(DATA["train"][0][:256]), DATA["train"][1][:256]).item()
    assert 1.8 < loss < 3.2, f"initial loss {loss:.2f} is far from ln 10 = {math.log(10):.2f}: check the inputs' scale and the last layer."


def test_can_overfit_one_batch():
    m = small_model()
    x, y = DATA["train"][0][:32], DATA["train"][1][:32]
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    m.train()
    for _ in range(150):
        opt.zero_grad()
        loss = nn.CrossEntropyLoss()(m(x), y)
        loss.backward()
        opt.step()
    assert loss.item() < 0.05, f"could not memorise one batch (loss {loss.item():.3f}): a bug in the model, the loss or the update."


def test_train_mode_random_eval_deterministic_and_batched_equals_single():
    m = small_model()
    x = DATA["train"][0][:16]
    m.train()
    assert not torch.equal(m(x), m(x)), "dropout should make two training-mode passes differ."
    m.eval()
    with torch.no_grad():
        assert torch.equal(m(x), m(x)), "eval mode must be deterministic."
        batch = m(x[:8])
        single = torch.cat([m(x[i:i + 1]) for i in range(8)])
    assert torch.allclose(batch, single, atol=1e-5), "in eval mode a batch and single images must agree (batch norm uses running stats)."


# ---------------------------------------------------------------- training and evaluation

def test_same_seed_same_weights_different_seed_differs():
    a, ha = ic.train_model(ic.Config(epochs=2, patience=5), DATA)
    b, _ = ic.train_model(ic.Config(epochs=2, patience=5), DATA)
    c, _ = ic.train_model(ic.Config(seed=1, epochs=2, patience=5), DATA)
    assert isinstance(ha, list) and len(ha) == 2 and "val_loss" in ha[0], "train_model returns (model, history list of per-epoch dicts)."
    assert all(torch.equal(p, q) for p, q in zip(a.parameters(), b.parameters())), (
        "the same seed must reproduce the run exactly: seed_everything(cfg.seed) first, and a seeded generator for the loader.")
    assert not all(torch.equal(p, q) for p, q in zip(a.parameters(), c.parameters())), "a different seed should give different weights."


def test_accuracy_and_evaluate_report():
    model, hist = ic.train_model(ic.Config(epochs=8, patience=4), DATA)        # at most 8 * 32 = 256 steps
    X, y = DATA["test"]
    rep = ic.evaluate(model, X, y)
    assert rep["accuracy"] >= 0.85, f"test accuracy {rep['accuracy']:.3f} < 0.85 (the chapter's model reaches about 0.98)."
    model.eval()
    with torch.no_grad():
        pred = model(X).argmax(1)
    assert abs(rep["accuracy"] - (pred == y).float().mean().item()) < 1e-6, "evaluate's accuracy must match the model's predictions."
    cm = torch.as_tensor(rep["confusion"])
    assert tuple(cm.shape) == (10, 10) and int(cm.sum()) == len(y), "confusion is a 10x10 count matrix over the test set."
    assert torch.equal(cm.sum(1), torch.bincount(y, minlength=10)), "confusion rows are TRUE classes (cm[true, predicted])."
    assert len(rep["per_class_recall"]) == 10 and all(0.0 <= r <= 1.0 for r in rep["per_class_recall"]), "ten recalls in [0, 1]."
    m = rep["mistakes"]
    assert len(m) == int((pred != y).sum()), "mistakes lists every wrong test prediction."
    confs = [t[3] for t in m]
    assert confs == sorted(confs, reverse=True), "mistakes are sorted by confidence, most confident first."


def test_artefact_round_trip_and_input_validation(tmp_path):
    cfg = ic.Config(epochs=2)
    model, _ = ic.train_model(cfg, DATA)
    path = tmp_path / "digits.pt"
    ic.save_artifact(model, cfg, DATA, path)
    torch.load(path, weights_only=True)
    pr = ic.Predictor.load(path)
    raw = X_RAW[:6].reshape(6, 8, 8)
    cls, conf = pr.predict(raw)
    cls2, conf2 = ic.Predictor(model, DATA["mean"], DATA["std"]).predict(raw)
    assert np.array_equal(cls, cls2) and np.allclose(conf, conf2, atol=1e-6), "a reloaded Predictor must predict exactly like the original."
    assert pr.predict(raw[0])[0].shape == (1,), "one (8, 8) image gives one prediction."
    for bad in [np.zeros((7, 7)), np.zeros((2, 8, 9)), X_RAW[:3].astype(float), np.full((8, 8), 99.0), np.full((8, 8), np.nan)]:
        with pytest.raises(ValueError):
            pr.predict(bad)
