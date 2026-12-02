import copy
import time
from pathlib import Path

import numpy as np
import pytest
import torch
import torch.nn.functional as F
from PIL import Image
from torch import nn

from solution import ImageFolderDataset, Predictor, fit, save_artifact, split_indices

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = DATA["X"].reshape(-1, 8, 8) / 16.0                     # floats in [0, 1]
Y_ALL = DATA["y"].astype(int)
NAMES = {5: "five", 6: "six", 7: "seven", 8: "eight", 9: "nine"}
CLASSES = sorted(NAMES.values())                               # ['eight', 'five', 'nine', 'seven', 'six']


def conv_block(c_in, c_out, pool=False):
    layers = [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]
    if pool:
        layers.append(nn.MaxPool2d(2))
    return nn.Sequential(*layers)


class SourceCNN(nn.Module):
    """The documented architecture of the checkpoint (the chapter's SmallCNN, section 9.3)."""
    def __init__(self, n_classes=10, channels=(16, 32)):
        super().__init__()
        c1, c2 = channels
        self.features = nn.Sequential(conv_block(1, c1, pool=True), conv_block(c1, c2))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(0.0), nn.Linear(c2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


@pytest.fixture(scope="module")
def project(tmp_path_factory):
    """Writes the image folder (digits 5-9, 20 PNGs per class, 3 stray colour files, one text file) and pretrains the source model."""
    torch.set_num_threads(1)
    root = tmp_path_factory.mktemp("custom_digits")
    rng = np.random.default_rng(0)
    for digit, name in NAMES.items():
        (root / name).mkdir()
        for j, i in enumerate(rng.choice(np.flatnonzero(Y_ALL == digit), 20, replace=False)):
            arr = (X_ALL[i] * 255).round().astype(np.uint8)
            if digit == 5 and j < 2:
                Image.fromarray(np.stack([arr] * 3, -1)).save(root / name / f"img_{j:02d}.png")              # RGB
            elif digit == 6 and j == 0:
                Image.fromarray(np.dstack([arr] * 3 + [np.full_like(arr, 255)])).save(root / name / f"img_{j:02d}.PNG")  # RGBA
            else:
                Image.fromarray(arr).save(root / name / f"img_{j:02d}.png")
    (root / "seven" / "notes.txt").write_text("not an image", encoding="utf-8")

    # "pretraining" on the source task: digits 0-4, never the target classes
    src = Y_ALL < 5
    Xs = torch.tensor(X_ALL[src], dtype=torch.float32)[:, None]
    ys = torch.tensor(Y_ALL[src])
    mean, std = float(Xs.mean()), float(Xs.std())
    torch.manual_seed(0)
    model = SourceCNN(5, (16, 32))
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    g = torch.Generator().manual_seed(0)
    model.train()
    for _ in range(150):
        idx = torch.randint(0, len(Xs), (32,), generator=g)
        opt.zero_grad()
        F.cross_entropy(model((Xs[idx] - mean) / std), ys[idx]).backward()
        opt.step()
    bundle_path = tmp_path_factory.mktemp("zoo") / "pretrained_bundle.pt"
    torch.save({"state_dict": model.state_dict(), "channels": (16, 32), "n_source_classes": 5, "mean": mean, "std": std, "size": 8},
               bundle_path)
    return {"root": root, "bundle": bundle_path, "mean": mean, "std": std, "state": copy.deepcopy(model.state_dict())}


@pytest.fixture(scope="module")
def ds(project):
    return ImageFolderDataset(project["root"], project["mean"], project["std"])


def test_dataset_reads_the_folder(project, ds):
    assert ds.classes == CLASSES, f"classes must be the sorted folder names {CLASSES}, got {ds.classes}."
    assert len(ds) == 100, f"5 classes x 20 images = 100 items (notes.txt is not an image), got {len(ds)}."
    assert sorted(np.bincount(ds.labels).tolist()) == [20] * 5, "each class must have 20 items, labelled with its index in classes."
    for i in range(len(ds)):
        assert ds.classes[ds.labels[i]] == Path(ds.files[i]).parent.name, "an item's label must be the index of its folder's name."
    x, y = ds[0]
    assert tuple(x.shape) == (1, 8, 8) and x.dtype == torch.float32, f"an item must be a float32 (1, 8, 8) tensor, got {tuple(x.shape)} {x.dtype}."
    with Image.open(ds.files[0]) as im:
        raw = np.asarray(im.convert("L"), dtype=np.float32) / 255.0
    want = (torch.from_numpy(raw) - project["mean"]) / project["std"]
    assert torch.allclose(x[0], want, atol=1e-5), "an item must be (pixel / 255 - mean) / std with the bundle's mean and std."
    for i, f in enumerate(ds.files):
        if Path(f).parent.name in ("five", "six") and Path(f).name in ("img_00.png", "img_01.png", "img_00.PNG"):
            assert tuple(ds[i][0].shape) == (1, 8, 8), f"{Path(f).name} is an RGB/RGBA file: convert('L') so it gives (1, 8, 8) too."


def test_split_is_disjoint_stratified_and_seeded(ds):
    tr, va, te = split_indices(ds.labels, seed=0)
    assert not (set(tr) & set(va) or set(tr) & set(te) or set(va) & set(te)), "the three splits must not share any item."
    assert sorted(tr + va + te) == list(range(100)), "every item must be in exactly one split."
    labels = np.array(ds.labels)
    for name, part, n in (("train", tr, 12), ("val", va, 4), ("test", te, 4)):
        counts = np.bincount(labels[part], minlength=5).tolist()
        assert counts == [n] * 5, f"{name} should hold {n} items of every class (stratified, 20/20/60 %), got {counts}."
    assert (tr, va, te) == tuple(split_indices(ds.labels, seed=0)), "the same seed must give the same split."
    assert te != split_indices(ds.labels, seed=1)[2], "a different seed should give a different split."


def test_head_strategy_trains_only_the_head(project, ds):
    split = split_indices(ds.labels, seed=0)
    model = fit(project["bundle"], ds, split, strategy="head", epochs=5, seed=0)
    assert tuple(model(torch.zeros(2, 1, 8, 8)).shape) == (2, 5), "the fitted model needs a new head with 5 outputs (one per class)."
    state = model.state_dict()
    for k, v in project["state"].items():
        if k.startswith("features."):
            assert torch.equal(state[k], v), (
                f"with strategy='head' the extractor must stay exactly as pretrained, but {k} changed. Freeze the features AND keep their "
                "batch-norm layers in eval mode while training (running statistics are buffers).")
    assert not model.training, "fit must return the model in eval mode."


def test_finetune_strategy_moves_the_extractor(project, ds):
    split = split_indices(ds.labels, seed=0)
    model = fit(project["bundle"], ds, split, strategy="finetune", epochs=2, seed=0)
    w = model.state_dict()["features.0.0.weight"]
    assert not torch.equal(w, project["state"]["features.0.0.weight"]), "with strategy='finetune' the extractor must train too (with a smaller lr)."


def test_finetune_accuracy_on_the_test_split_three_seeds(project, ds):
    t0 = time.perf_counter()
    accs = []
    for seed in (0, 1, 2):
        split = split_indices(ds.labels, seed=seed)
        model = fit(project["bundle"], ds, split, strategy="finetune", epochs=30, seed=seed)
        X = torch.stack([ds[i][0] for i in split[2]])
        y = torch.tensor([ds.labels[i] for i in split[2]])
        with torch.no_grad():
            accs.append((model(X).argmax(1) == y).float().mean().item())
    shown = ", ".join(f"{a:.2f}" for a in accs)
    assert min(accs) >= 0.6 and sum(accs) / 3 >= 0.75, (
        f"test accuracies {shown} on the three seeds (20 test images each); expected every seed >= 0.60 and a mean >= 0.75 (chance is "
        "0.20). Check the normalisation (the bundle's mean and std), that the pretrained weights are loaded before the head is replaced, "
        "the two learning rates, and the training loop.")
    assert time.perf_counter() - t0 < 30, "fitting took too long; 30 epochs of 60 images should take about a second."


def test_artifact_round_trip_and_input_validation(project, ds, tmp_path):
    split = split_indices(ds.labels, seed=0)
    model = fit(project["bundle"], ds, split, strategy="head", epochs=10, seed=0)
    path = tmp_path / "classifier.pt"
    save_artifact(path, model, project["bundle"], ds.classes)
    pred = Predictor(path)
    X = torch.stack([ds[i][0] for i in split[2]])
    with torch.no_grad():
        want = model(X).argmax(1).tolist()
    for i, k in zip(split[2], want):
        out = pred.predict(ds.files[i])
        assert out["label"] == ds.classes[k], (
            f"the Predictor says {out['label']!r} for {Path(ds.files[i]).name}, the in-memory model {ds.classes[k]!r}. The artefact must "
            "hold the weights, the class names and the normalisation.")
        assert 0.0 < out["confidence"] <= 1.0, "confidence must be a probability in (0, 1]."
    with Image.open(ds.files[0]) as im:
        assert pred.predict(im.copy())["label"] in ds.classes, "predict must also accept a PIL image."
    with pytest.raises(ValueError):
        pred.predict(Image.new("L", (9, 9)))
