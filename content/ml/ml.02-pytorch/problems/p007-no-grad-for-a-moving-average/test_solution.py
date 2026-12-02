import copy

import torch
from torch import nn

from solution import ema_update


def pair(seed):
    torch.manual_seed(seed)
    online = nn.Sequential(nn.Linear(4, 6), nn.ReLU(), nn.Linear(6, 2))
    target = nn.Sequential(nn.Linear(4, 6), nn.ReLU(), nn.Linear(6, 2))
    return target, online


def test_example():
    target, online = nn.Linear(1, 1), nn.Linear(1, 1)
    with torch.no_grad():
        target.weight.fill_(1.0); target.bias.fill_(0.0)
        online.weight.fill_(3.0); online.bias.fill_(2.0)
    result = ema_update(target, online, 0.75)
    assert result is None, "ema_update changes target in place and returns nothing."
    assert abs(target.weight.item() - 1.5) < 1e-6, (
        f"weight should be 0.75*1 + 0.25*3 = 1.5, got {target.weight.item()}: tau multiplies the TARGET, (1 - tau) the online value.")
    assert abs(target.bias.item() - 0.5) < 1e-6, f"bias should be 0.75*0 + 0.25*2 = 0.5, got {target.bias.item()}: update every parameter."


def test_every_parameter_follows_formula():
    target, online = pair(0)
    t0 = [p.detach().clone() for p in target.parameters()]
    o0 = [p.detach().clone() for p in online.parameters()]
    ema_update(target, online, 0.9)
    for i, (t, a, b) in enumerate(zip(target.parameters(), t0, o0)):
        assert torch.allclose(t, 0.9 * a + 0.1 * b, atol=1e-6), (
            f"parameter {i} of target is wrong: expected 0.9 * old target + 0.1 * online for every parameter, in the order of parameters().")


def test_no_graph_and_still_trainable_leaf():
    target, online = pair(1)
    ema_update(target, online, 0.5)
    for i, t in enumerate(target.parameters()):
        assert t.grad_fn is None and t.is_leaf, (
            f"target parameter {i} now has a grad_fn: the update was recorded by autograd. Do it inside torch.no_grad(), in place.")
        assert isinstance(t, nn.Parameter) and t.requires_grad, (
            f"target parameter {i} is no longer an nn.Parameter that requires grad: change it in place (mul_, add_, copy_), "
            "do not replace it with a new tensor.")
    assert len(list(target.parameters())) == 4, "target must still have its 4 registered parameters."


def test_online_untouched_including_gradients():
    target, online = pair(2)
    online(torch.randn(8, 4)).pow(2).mean().backward()
    w0 = [p.detach().clone() for p in online.parameters()]
    g0 = [p.grad.clone() for p in online.parameters()]
    ema_update(target, online, 0.99)
    for i, (p, w, g) in enumerate(zip(online.parameters(), w0, g0)):
        assert torch.equal(p.detach(), w), f"online parameter {i} changed: only the TARGET is updated."
        assert p.grad is not None and torch.equal(p.grad, g), (
            f"online parameter {i} lost or changed its gradient: ema_update must not zero or touch the online model's .grad.")
    assert all(p.grad is None for p in target.parameters()), "target parameters got a .grad: no backward pass belongs in ema_update."


def test_tau_one_and_zero():
    target, online = pair(3)
    t0 = copy.deepcopy(target)
    ema_update(target, online, 1.0)
    assert all(torch.equal(a, b) for a, b in zip(target.parameters(), t0.parameters())), "tau = 1 must leave the target unchanged."
    ema_update(target, online, 0.0)
    assert all(torch.allclose(a, b) for a, b in zip(target.parameters(), online.parameters())), "tau = 0 must copy the online weights."
