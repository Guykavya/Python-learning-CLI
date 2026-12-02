import numpy as np
import torch

from solution import channel_stats, normalise, prepare, to_nchw


def make_batch(n, h, w, seed, offset=(0, 0, 0)):
    """uint8 (N, H, W, 3) images whose three channels have different brightness."""
    g = torch.Generator().manual_seed(seed)
    base = torch.randint(0, 120, (n, h, w, 3), generator=g)
    return (base + torch.tensor([10, 60, 120]) + torch.tensor(offset)).clamp(0, 255).to(torch.uint8)


def test_to_nchw_shape_dtype_and_range():
    b = make_batch(4, 5, 6, seed=0)
    x = to_nchw(b)
    assert tuple(x.shape) == (4, 3, 5, 6), f"(N, H, W, C) = (4, 5, 6, 3) must become (N, C, H, W) = (4, 3, 5, 6), got {tuple(x.shape)}."
    assert x.dtype == torch.float32, f"the result must be float32, got {x.dtype}. Call .float() before dividing."
    assert 0.0 <= x.min().item() and x.max().item() <= 1.0, "values must lie in [0, 1]: divide by 255."


def test_to_nchw_moves_each_pixel_to_the_right_place():
    b = make_batch(2, 3, 4, seed=1)
    x = to_nchw(b)
    for n, h, w, c in [(0, 0, 0, 0), (1, 2, 3, 2), (0, 1, 2, 1), (1, 0, 3, 0)]:
        want = b[n, h, w, c].item() / 255.0
        got = x[n, c, h, w].item()
        assert abs(got - want) < 1e-6, (
            f"pixel batch[{n}, {h}, {w}, {c}] must end up at [{n}, {c}, {h}, {w}] (value {want:.4f}), found {got:.4f}. "
            "reshape gives the right shape with scrambled values; use permute(0, 3, 1, 2).")
    assert b.dtype == torch.uint8, "do not change the input batch."


def test_channel_stats_small_example():
    x = torch.tensor([[[[0.0], [0.4]], [[1.0], [0.0]], [[0.2], [1.0]]]])          # (1, 3, 2, 1)
    mean, std = channel_stats(x)
    assert tuple(mean.shape) == (3,) and tuple(std.shape) == (3,), "mean and std must have one value per channel: shape (C,)."
    assert torch.allclose(mean, torch.tensor([0.2, 0.5, 0.6]), atol=1e-6), f"per-channel means should be [0.2, 0.5, 0.6], got {mean.tolist()}."
    assert torch.allclose(std, torch.tensor([0.2, 0.5, 0.4]), atol=1e-6), (
        f"per-channel population stds should be [0.2, 0.5, 0.4], got {std.tolist()}. Use correction=0 (divide by n, not n - 1).")


def test_channel_stats_matches_numpy():
    x = to_nchw(make_batch(6, 4, 5, seed=2)).double()
    mean, std = channel_stats(x)
    a = x.numpy()
    np.testing.assert_allclose(mean.numpy(), a.mean(axis=(0, 2, 3)), rtol=1e-10,
                               err_msg="the mean must be taken over N, H and W for each channel: dim=(0, 2, 3).")
    np.testing.assert_allclose(std.numpy(), a.std(axis=(0, 2, 3)), rtol=1e-10,
                               err_msg="the std must be the population std over N, H and W for each channel (correction=0).")


def test_normalise_is_per_channel_and_not_in_place():
    x = to_nchw(make_batch(5, 4, 4, seed=3))
    keep = x.clone()
    mean, std = torch.tensor([0.1, 0.5, 0.9]), torch.tensor([0.5, 0.25, 2.0])
    y = normalise(x, mean, std)
    assert torch.equal(x, keep), "normalise must not change its input in place."
    want = (x - mean.view(1, 3, 1, 1)) / std.view(1, 3, 1, 1)
    assert tuple(y.shape) == tuple(x.shape), f"normalise must keep the shape {tuple(x.shape)}, got {tuple(y.shape)}."
    assert torch.allclose(y, want, atol=1e-6), "channel c must use mean[c] and std[c]: reshape them to (1, C, 1, 1) before broadcasting."


def test_prepare_uses_training_statistics_only():
    train_u8 = make_batch(40, 6, 6, seed=4)
    val_u8 = make_batch(10, 6, 6, seed=5, offset=(30, -20, 10))          # validation images look a little different
    train_x, val_x, mean, std = prepare(train_u8, val_u8)
    tr = train_u8.permute(0, 3, 1, 2).double() / 255
    va = val_u8.permute(0, 3, 1, 2).double() / 255
    m, s = tr.mean(dim=(0, 2, 3)), tr.std(dim=(0, 2, 3), correction=0)
    assert torch.allclose(mean.double(), m, atol=1e-5) and torch.allclose(std.double(), s, atol=1e-5), (
        "prepare must return the statistics of the TRAINING images only, not of train and validation together.")
    assert torch.allclose(train_x.mean(dim=(0, 2, 3)), torch.zeros(3), atol=1e-4), "normalised training images must have mean 0 per channel."
    assert torch.allclose(train_x.std(dim=(0, 2, 3), correction=0), torch.ones(3), atol=1e-4), "normalised training images must have std 1 per channel."
    want_val = (va - m.view(1, 3, 1, 1)) / s.view(1, 3, 1, 1)
    assert torch.allclose(val_x.double(), want_val, atol=1e-4), (
        "validation images must be normalised with the TRAINING mean and std. Their own mean is then not exactly 0, and that is correct.")
