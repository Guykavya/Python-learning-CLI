import math

import torch

from solution import pairwise_sq_dists, standardise


def slow_standardise(x, dim):
    rows = x.tolist() if dim == 1 else x.t().tolist()
    out = []
    for r in rows:
        m = sum(r) / len(r)
        s = math.sqrt(sum((v - m) ** 2 for v in r) / len(r))
        out.append([(v - m) / s for v in r])
    t = torch.tensor(out, dtype=torch.float64)
    return t if dim == 1 else t.t()


def test_standardise_example():
    x = torch.tensor([[1.0, 2.0], [3.0, 6.0]])
    out0 = standardise(x, 0)
    assert tuple(out0.shape) == (2, 2), (
        f"the result must have x's shape (2, 2), got {tuple(out0.shape)}: use keepdim=True so the mean broadcasts back.")
    assert torch.allclose(out0, torch.tensor([[-1.0, -1.0], [1.0, 1.0]])), (
        f"standardise(x, 0) should be [[-1, -1], [1, 1]], got {out0.tolist()}: dim=0 means each COLUMN gets its own mean and std; "
        "use the population std (divide by n), not torch.std's default n - 1.")
    out1 = standardise(x, 1)
    assert torch.allclose(out1, torch.tensor([[-1.0, 1.0], [-1.0, 1.0]])), (
        f"standardise(x, 1) should be [[-1, 1], [-1, 1]], got {out1.tolist()}: dim=1 standardises each row.")


def test_standardise_matches_slow_version():
    x = torch.randn(5, 7, dtype=torch.float64) * 3 + 2
    for dim in (0, 1):
        out = standardise(x, dim)
        assert torch.allclose(out, slow_standardise(x, dim), atol=1e-10), (
            f"standardise(x, {dim}) on a 5x7 tensor differs from the slow loop version: mean and population std along dim {dim}, "
            "with keepdim=True.")
        assert torch.allclose(out.mean(dim), torch.zeros(1, dtype=torch.float64), atol=1e-10), f"after standardising, the mean along dim {dim} must be 0."


def test_standardise_leaves_input_alone():
    x = torch.randn(4, 3)
    x0 = x.clone()
    standardise(x, 0)
    assert torch.equal(x, x0), "standardise changed x: use x - mean (a new tensor), not x.sub_(mean)."


def test_pairwise_example():
    a = torch.tensor([[0.0, 0.0], [1.0, 1.0]])
    b = torch.tensor([[1.0, 0.0], [3.0, 4.0], [0.0, 0.0]])
    out = pairwise_sq_dists(a, b)
    assert tuple(out.shape) == (2, 3), f"shape should be (n, m) = (2, 3), got {tuple(out.shape)}: one row per point of a, one column per point of b."
    expected = torch.tensor([[1.0, 25.0, 0.0], [1.0, 13.0, 2.0]])
    assert torch.allclose(out, expected), (
        f"expected {expected.tolist()}, got {out.tolist()}: SQUARED distances (no sqrt), summed over the last dimension d.")


def test_pairwise_matches_double_loop():
    a = torch.randn(6, 4, dtype=torch.float64)
    b = torch.randn(5, 4, dtype=torch.float64)
    out = pairwise_sq_dists(a, b)
    for i in range(6):
        for j in range(5):
            want = ((a[i] - b[j]) ** 2).sum().item()
            assert abs(out[i, j].item() - want) < 1e-9, (
                f"entry [{i}, {j}] is {out[i, j].item()}, expected {want}: entry [i, j] compares row i of a with row j of b.")
    out_t = pairwise_sq_dists(b, a)
    assert torch.allclose(out_t, out.t()), "pairwise_sq_dists(b, a) must be the transpose of pairwise_sq_dists(a, b)."


def test_pairwise_one_dimensional_points_and_size():
    a = torch.tensor([[1.0], [4.0]])
    b = torch.tensor([[0.0], [2.0], [5.0]])
    assert torch.allclose(pairwise_sq_dists(a, b), torch.tensor([[1.0, 1.0, 16.0], [16.0, 4.0, 1.0]])), (
        "with d = 1 the answer is (a_i - b_j)^2: check the broadcasting a[:, None, :] - b[None, :, :].")
    big = pairwise_sq_dists(torch.randn(300, 8), torch.randn(200, 8))
    assert tuple(big.shape) == (300, 200), f"a (300, 8) and a (200, 8) input give (300, 200), got {tuple(big.shape)}."
