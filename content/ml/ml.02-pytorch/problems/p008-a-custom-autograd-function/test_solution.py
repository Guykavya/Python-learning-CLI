import torch

from solution import ClampSTE


def test_is_an_autograd_function():
    assert issubclass(ClampSTE, torch.autograd.Function), "ClampSTE must subclass torch.autograd.Function."
    x = torch.tensor([0.5], requires_grad=True)
    y = ClampSTE.apply(x, -1.0, 1.0)
    assert y.grad_fn is not None and "ClampSTE" in type(y.grad_fn).__name__, (
        "the output's grad_fn should be ClampSTE's backward node: call ClampSTE.apply(x, lo, hi) and return a new tensor from forward.")


def test_forward_values():
    x = torch.tensor([-2.0, -0.5, 0.5, 3.0], requires_grad=True)
    y = ClampSTE.apply(x, -1.0, 1.0)
    assert y.tolist() == [-1.0, -0.5, 0.5, 1.0], (
        f"forward should clamp into [-1, 1]: [-1.0, -0.5, 0.5, 1.0], got {y.tolist()}.")
    assert x.tolist() == [-2.0, -0.5, 0.5, 3.0], "forward changed its input x: return x.clamp(lo, hi), not x.clamp_(lo, hi)."


def test_backward_example():
    x = torch.tensor([-2.0, -0.5, 0.5, 3.0], requires_grad=True)
    (ClampSTE.apply(x, -1.0, 1.0) * torch.tensor([1.0, 2.0, 3.0, 4.0])).sum().backward()
    got = x.grad.tolist()
    assert got[1:3] == [2.0, 3.0], f"inside the range the incoming gradient passes unchanged: expected 2.0 and 3.0, got {got[1:3]}."
    assert got[0] == 0.0 and got[3] == 0.0, (
        f"outside [lo, hi] the gradient must be 0, got {got[0]} and {got[3]}: mask grad_out with (lo <= x <= hi) using the SAVED input.")


def test_edges_count_as_inside():
    x = torch.tensor([-1.0, 1.0], requires_grad=True)
    ClampSTE.apply(x, -1.0, 1.0).sum().backward()
    assert x.grad.tolist() == [1.0, 1.0], f"x exactly at lo or hi is inside (lo <= x <= hi): expected [1.0, 1.0], got {x.grad.tolist()}."


def test_gradcheck_away_from_edges():
    g = torch.Generator().manual_seed(0)
    x = torch.rand(12, generator=g, dtype=torch.float64) * 6 - 3
    x = x[(x - 1.0).abs() > 0.05]
    x = x[(x + 1.0).abs() > 0.05].clone().requires_grad_(True)
    ok = torch.autograd.gradcheck(lambda t: ClampSTE.apply(t, -1.0, 1.0), (x,), raise_exception=False)
    assert ok, "gradcheck failed: the hand-written backward disagrees with finite differences (1 inside the range, 0 outside)."
    x2 = (torch.rand(3, 4, generator=g, dtype=torch.float64) * 1.6 - 0.8).requires_grad_(True)
    assert torch.autograd.gradcheck(lambda t: ClampSTE.apply(t, -1.0, 1.0), (x2,), raise_exception=False), (
        "gradcheck failed on a (3, 4) input that is all inside the range: the backward must keep grad_out's shape.")


def test_other_range():
    x = torch.tensor([0.0, 0.2, 0.9], requires_grad=True)
    y = ClampSTE.apply(x, 0.1, 0.5)
    assert torch.allclose(y, torch.tensor([0.1, 0.2, 0.5])), f"with lo=0.1, hi=0.5 expected [0.1, 0.2, 0.5], got {y.tolist()}: use lo and hi, not -1 and 1."
    y.sum().backward()
    assert x.grad.tolist() == [0.0, 1.0, 0.0], f"expected gradient [0, 1, 0], got {x.grad.tolist()}: store lo and hi on ctx for backward."
