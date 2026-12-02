import numpy as np
import torch

from solution import to_batch


def example():
    X = np.zeros((2, 64), dtype=np.uint8)
    X[0, 0] = 16; X[0, 9] = 8; X[1, 63] = 4
    return X


def test_shape_and_dtype():
    b = to_batch(example())
    assert isinstance(b, torch.Tensor), f"return a torch tensor, got {type(b).__name__}: torch.tensor(X) or torch.from_numpy(X)."
    assert tuple(b.shape) == (2, 1, 8, 8), (
        f"shape should be (N, 1, 8, 8) = (2, 1, 8, 8), got {tuple(b.shape)}: a conv layer needs the channel dimension of size 1.")
    assert b.dtype == torch.float32, (
        f"dtype should be torch.float32, got {b.dtype}: uint8 cannot hold 0.5, and float64 does not match a network's float32 weights.")


def test_values_scaled_and_placed():
    b = to_batch(example())
    assert b[0, 0, 0, 0].item() == 1.0, f"pixel value 16 should become 1.0, got {b[0, 0, 0, 0].item()}: divide by 16 (the maximum), not 255."
    assert b[0, 0, 1, 1].item() == 0.5, (
        f"pixel 9 (value 8) belongs at row 1, column 1 and should be 0.5, got {b[0, 0, 1, 1].item()}: reshape row by row (row-major).")
    assert b[1, 0, 7, 7].item() == 0.25, f"the last pixel of image 1 should be 4/16 = 0.25, got {b[1, 0, 7, 7].item()}."
    assert b.sum().item() == 1.75, f"all other pixels are 0, so the sum should be 1.75, got {b.sum().item()}."


def test_matches_rows_on_random_images():
    X = np.random.default_rng(0).integers(0, 17, size=(10, 64)).astype(np.uint8)
    b = to_batch(X)
    assert float(b.min()) >= 0.0 and float(b.max()) <= 1.0, "values must stay in [0, 1]: divide by 16."
    for i in range(10):
        expected = torch.tensor(X[i].reshape(8, 8) / 16.0, dtype=torch.float32)
        assert torch.equal(b[i, 0], expected), f"image {i} differs from row {i} of X reshaped to 8x8 and divided by 16: keep the row order."


def test_input_not_changed():
    X = np.random.default_rng(1).integers(0, 17, size=(5, 64)).astype(np.uint8)
    X0 = X.copy()
    b = to_batch(X)
    b += 1.0
    assert X.dtype == np.uint8 and np.array_equal(X, X0), (
        "X changed: build a new float tensor (torch.tensor(X, dtype=torch.float32)) and never write into a view of X.")
