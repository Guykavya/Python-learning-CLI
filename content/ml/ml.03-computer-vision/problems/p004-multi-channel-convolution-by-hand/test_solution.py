import pytest
import torch
import torch.nn.functional as F

import solution

REAL_CONV = F.conv2d


def no_library_conv(*args, **kwargs):
    raise AssertionError("conv2d_naive must not call F.conv2d / torch.conv2d / nn.Conv2d: write the loops yourself.")


@pytest.fixture
def run(monkeypatch):
    def call(x, w, b, padding, stride):
        monkeypatch.setattr(F, "conv2d", no_library_conv)
        monkeypatch.setattr(torch, "conv2d", no_library_conv)
        try:
            return solution.conv2d_naive(x, w, b, padding=padding, stride=stride)
        finally:
            monkeypatch.undo()
    return call


def make(n, c_in, h, w, c_out, k, seed):
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, c_in, h, w, generator=g, dtype=torch.float64)
    weight = torch.randn(c_out, c_in, k, k, generator=g, dtype=torch.float64)
    bias = torch.randn(c_out, generator=g, dtype=torch.float64)
    return x, weight, bias


CASES = [
    # (N, C_in, H, W, C_out, k, padding, stride)
    (2, 3, 7, 7, 4, 3, 1, 1),
    (2, 3, 7, 7, 4, 3, 1, 2),
    (2, 3, 8, 8, 4, 3, 0, 2),
    (1, 3, 5, 9, 2, 3, 1, 1),
    (2, 3, 4, 4, 5, 1, 0, 1),
    (1, 2, 6, 6, 3, 2, 0, 2),
]


@pytest.mark.parametrize("case", CASES, ids=[f"N{c[0]}-Cin{c[1]}-{c[2]}x{c[3]}-Cout{c[4]}-k{c[5]}-p{c[6]}-s{c[7]}" for c in CASES])
def test_matches_pytorch(run, case):
    n, c_in, h, w, c_out, k, padding, stride = case
    x, weight, bias = make(n, c_in, h, w, c_out, k, seed=sum(case))
    want = REAL_CONV(x, weight, bias, stride=stride, padding=padding)
    got = run(x, weight, bias, padding, stride)
    assert tuple(got.shape) == tuple(want.shape), (
        f"for input {tuple(x.shape)}, k={k}, padding={padding}, stride={stride} the output shape must be {tuple(want.shape)}, "
        f"got {tuple(got.shape)}. H_out = (H + 2*padding - k) // stride + 1, and W_out the same with W.")
    assert got.dtype == x.dtype, f"the output must have the input's dtype ({x.dtype}), got {got.dtype}: torch.zeros(..., dtype=x.dtype)."
    assert torch.allclose(got, want, atol=1e-10, rtol=0), (
        "values differ from F.conv2d. Check: the window starts at (i*stride, j*stride) in the PADDED input, it covers all input "
        "channels, the bias is added once, and the kernel is not flipped.")


def test_example_from_the_statement(run):
    x = torch.arange(16.0).reshape(1, 1, 4, 4)
    w = torch.ones(2, 1, 2, 2)
    w[1] = -1
    b = torch.tensor([0.0, 100.0])
    got = run(x, w, b, 0, 2)
    want = torch.tensor([[[[10.0, 18.0], [42.0, 50.0]], [[90.0, 82.0], [58.0, 50.0]]]])
    assert torch.equal(got, want), f"the example in problem.md should give {want.tolist()}, got {got.tolist()}."


def test_does_not_change_the_input(run):
    x, weight, bias = make(1, 2, 5, 5, 2, 3, seed=7)
    keep = x.clone()
    run(x, weight, bias, 1, 1)
    assert torch.equal(x, keep), "conv2d_naive must not modify x (pad into a new tensor)."
