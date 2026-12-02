import math

import torch
from torch import nn

from solution import clip_and_step


def global_norm(model):
    return math.sqrt(sum(float((p.grad ** 2).sum()) for p in model.parameters() if p.grad is not None))


def test_example():
    p = nn.Parameter(torch.tensor([3.0, 4.0]))
    model = nn.Module(); model.p = p
    (p * torch.tensor([300.0, 400.0])).sum().backward()
    opt = torch.optim.SGD([p], lr=1.0)
    norm = clip_and_step(model, opt, 1.0)
    assert isinstance(norm, float), f"return a Python float, got {type(norm).__name__}: float(total)."
    assert abs(norm - 500.0) < 1e-3, f"the returned value must be the norm BEFORE clipping, 500.0, got {norm}."
    assert torch.allclose(p.grad, torch.tensor([0.6, 0.8]), atol=1e-5), (
        f"after clipping the gradient should be [0.6, 0.8] (same direction, norm 1), got {p.grad.tolist()}.")
    assert torch.allclose(p.detach(), torch.tensor([2.4, 3.2]), atol=1e-5), (
        f"the step must use the CLIPPED gradient: expected [2.4, 3.2], got {p.tolist()}. Clip first, then opt.step().")


def test_global_norm_over_all_parameters():
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(5, 8), nn.Tanh(), nn.Linear(8, 3))
    (model(torch.randn(16, 5) * 20).pow(2).sum()).backward()
    before = global_norm(model)
    assert before > 2.0, "test setup: the gradient should be large"
    grads0 = [p.grad.clone() for p in model.parameters()]
    w0 = [p.detach().clone() for p in model.parameters()]
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    norm = clip_and_step(model, opt, 2.0)
    assert abs(norm - before) / before < 1e-4, f"returned {norm}, but the global norm before clipping was {before:.4f}."
    after = global_norm(model)
    assert after <= 2.0 + 1e-4, f"after clipping the global norm must be <= 2.0, got {after:.4f}."
    scale = 2.0 / before
    for i, (p, g0, w) in enumerate(zip(model.parameters(), grads0, w0)):
        assert torch.allclose(p.grad, g0 * scale, rtol=1e-4, atol=1e-6), (
            f"parameter {i}: clipping by GLOBAL norm scales every gradient by the same factor (max_norm / total norm); "
            "clipping each parameter separately changes the direction.")
        assert torch.allclose(p.detach(), w - 0.1 * p.grad, atol=1e-5), f"parameter {i} was not updated with the clipped gradient."


def test_small_gradient_not_changed():
    torch.manual_seed(1)
    model = nn.Linear(3, 2)
    model(torch.randn(4, 3) * 0.01).sum().backward()
    g0 = [p.grad.clone() for p in model.parameters()]
    before = global_norm(model)
    opt = torch.optim.SGD(model.parameters(), lr=0.5)
    norm = clip_and_step(model, opt, 100.0)
    assert abs(norm - before) < 1e-5, "the returned norm must be the true norm even when no clipping happens."
    for p, g in zip(model.parameters(), g0):
        assert torch.allclose(p.grad, g), "a gradient below max_norm must not be rescaled."
