from pathlib import Path

import numpy as np
import torch

from solution import DigitImages

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X = torch.tensor(DATA["X"][:50] / 16.0, dtype=torch.float32)
Y = torch.tensor(DATA["y"][:50], dtype=torch.long)


def all_rolls(img):
    return [torch.roll(img, shifts=(dy, dx), dims=(1, 2)) for dy in (-1, 0, 1) for dx in (-1, 0, 1)]


def test_len_shapes_dtypes():
    ds = DigitImages(X, Y)
    assert len(ds) == 50, f"len(ds) should be the number of examples, 50, got {len(ds)}."
    img, label = ds[3]
    assert tuple(img.shape) == (1, 8, 8), f"an item image must be (1, 8, 8) (channel, height, width), got {tuple(img.shape)}."
    assert img.dtype == torch.float32, f"image dtype should stay float32, got {img.dtype}."
    assert label.dtype == torch.long and label.dim() == 0, "the label must be y[i]: a 0-dim long tensor (what CrossEntropyLoss needs)."
    assert label.item() == Y[3].item(), "ds[i] must return the label of example i."


def test_no_augmentation_returns_exact_image():
    ds = DigitImages(X, Y, augment=False)
    for i in (0, 7, 49):
        a, b = ds[i][0], ds[i][0]
        assert torch.equal(a, X[i].reshape(1, 8, 8)), f"without augment, ds[{i}] must equal row {i} of X reshaped to (1, 8, 8), row by row."
        assert torch.equal(a, b), "without augment two fetches must be identical."


def test_augmentation_is_a_one_pixel_roll_and_varies():
    ds = DigitImages(X, Y, augment=True, seed=0)
    base = X[5].reshape(1, 8, 8)
    fetched = [ds[5][0] for _ in range(30)]
    for f in fetched:
        assert any(torch.equal(f, r) for r in all_rolls(base)), (
            "an augmented image must be the original rolled by (dy, dx) with dy, dx in {-1, 0, 1}, on dims (1, 2).")
    distinct = {tuple(f.flatten().tolist()) for f in fetched}
    assert len(distinct) >= 3, (
        f"30 augmented fetches of one image gave only {len(distinct)} different images: draw a NEW shift on every fetch "
        "(the generator is created once, in __init__, and used in __getitem__).")


def test_same_seed_same_sequence_different_seed_differs():
    a, b, c = DigitImages(X, Y, True, 0), DigitImages(X, Y, True, 0), DigitImages(X, Y, True, 1)
    seq_a = [a[i % 50][0] for i in range(40)]
    seq_b = [b[i % 50][0] for i in range(40)]
    seq_c = [c[i % 50][0] for i in range(40)]
    assert all(torch.equal(p, q) for p, q in zip(seq_a, seq_b)), (
        "two datasets with the same seed must give the same sequence: use np.random.default_rng(seed), not the global random state.")
    assert not all(torch.equal(p, q) for p, q in zip(seq_a, seq_c)), "seed 0 and seed 1 gave the same 40 shifts: use the seed argument."


def test_x_not_changed():
    X0 = X.clone()
    ds = DigitImages(X, Y, augment=True, seed=2)
    for i in range(20):
        ds[i]
    assert torch.equal(X, X0), "X changed: torch.roll returns a new tensor; never write the shifted image back into X."
