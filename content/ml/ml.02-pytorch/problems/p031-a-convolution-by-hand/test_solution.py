import pytest
import torch
import torch.nn.functional as F

REAL_CONV = F.conv2d


@pytest.fixture(autouse=True)
def no_library_conv(monkeypatch):
    def refuse(*args, **kwargs):
        raise AssertionError("conv2d_naive must not call F.conv2d / torch.conv2d: compute the sums yourself.")
    monkeypatch.setattr(F, "conv2d", refuse)
    monkeypatch.setattr(torch, "conv2d", refuse)


def referee(img, kernel):
    return REAL_CONV(img[None, None], kernel[None, None])[0, 0]


from solution import conv2d_naive  # noqa: E402


def test_edge_example():
    step = torch.zeros(6, 6); step[:, 3:] = 1
    edge = torch.tensor([[-1.0, 0.0, 1.0]] * 3)
    out = conv2d_naive(step, edge)
    assert tuple(out.shape) == (4, 4), f"a 6x6 image and a 3x3 kernel give a (4, 4) output (6 - 3 + 1), got {tuple(out.shape)}."
    if torch.equal(out, -referee(step, edge)):
        pytest.fail("you got -3 where PyTorch gets 3: you FLIPPED the kernel (true convolution). PyTorch computes cross-correlation: "
                    "multiply img[i:i+kh, j:j+kw] by the kernel as it is.")
    assert torch.equal(out, referee(step, edge)), f"expected columns [0, 3, 3, 0] in every row, got {out.tolist()}."


def test_matches_conv2d_on_random_inputs():
    g = torch.Generator().manual_seed(0)
    for H, W, kh, kw in [(8, 8, 3, 3), (7, 5, 2, 3), (5, 9, 4, 1), (4, 4, 4, 4)]:
        img, ker = torch.randn(H, W, generator=g), torch.randn(kh, kw, generator=g)
        out = conv2d_naive(img, ker)
        assert tuple(out.shape) == (H - kh + 1, W - kw + 1), (
            f"image {H}x{W} with kernel {kh}x{kw} should give {(H - kh + 1, W - kw + 1)}, got {tuple(out.shape)}: "
            "rows use kh, columns use kw.")
        assert torch.allclose(out, referee(img, ker), atol=1e-5), (
            f"image {H}x{W}, kernel {kh}x{kw}: values differ from F.conv2d. out[i, j] = sum(img[i:i+kh, j:j+kw] * kernel), "
            "kernel not flipped, rows before columns.")


def test_inputs_not_changed_and_float64():
    img = torch.randn(5, 5, dtype=torch.float64)
    ker = torch.randn(3, 3, dtype=torch.float64)
    i0, k0 = img.clone(), ker.clone()
    out = conv2d_naive(img, ker)
    assert torch.equal(img, i0) and torch.equal(ker, k0), "conv2d_naive changed its inputs."
    assert torch.allclose(out.double(), referee(img, ker), atol=1e-12), "float64 inputs should give float64-accurate results."
