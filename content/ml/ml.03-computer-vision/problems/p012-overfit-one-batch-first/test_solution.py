from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from solution import overfit_check

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32).reshape(-1, 1, 8, 8)
X_ALL = (X_ALL - X_ALL.mean()) / X_ALL.std()
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)


def conv_block(c_in, c_out, pool=False):
    layers = [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]
    if pool:
        layers.append(nn.MaxPool2d(2))
    return nn.Sequential(*layers)


def healthy():
    return nn.Sequential(conv_block(1, 16, pool=True), conv_block(16, 32), nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(32, 10))


def broken():
    m = nn.Sequential(nn.Conv2d(1, 8, 3, padding=1), nn.ReLU(), nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(8, 1), nn.Linear(1, 10))
    for p in m[0].parameters():
        p.requires_grad_(False)                       # a frozen first layer ...
    return m                                          # ... and a 1-unit bottleneck


def batch(seed):
    idx = torch.randperm(len(X_ALL), generator=torch.Generator().manual_seed(seed))[:32]
    return X_ALL[idx], Y_ALL[idx]


def test_returns_a_float():
    torch.manual_seed(0)
    xb, yb = batch(0)
    out = overfit_check(healthy(), xb, yb, steps=3)
    assert isinstance(out, float), f"return the last loss as a Python float (loss.item()), got {type(out).__name__}."


def test_healthy_model_memorises_the_batch():
    for seed in (0, 1, 2):
        torch.manual_seed(seed)
        xb, yb = batch(seed)
        loss = overfit_check(healthy(), xb, yb)
        assert loss < 0.05, (
            f"seed {seed}: a healthy CNN should reach a loss below 0.05 on one batch in 100 Adam steps (lr 1e-2), got {loss:.4f}. "
            "Is there a zero_grad() and an opt.step() in every step, the same batch every time, and train mode?")


def test_broken_model_is_reported_as_broken():
    torch.manual_seed(0)
    xb, yb = batch(0)
    m = broken()
    frozen_before = m[0].weight.detach().clone()
    loss = overfit_check(m, xb, yb)
    assert loss > 0.5, (
        f"the broken model (frozen first conv, 1-unit bottleneck) cannot memorise 10 classes, yet you report {loss:.4f}. "
        "Return the real last loss.")
    assert torch.equal(m[0].weight, frozen_before), "parameters with requires_grad=False must not change."


def test_lr_zero_returns_the_untouched_loss_and_steps_are_counted():
    torch.manual_seed(0)
    xb, yb = batch(1)
    m = healthy()
    m.train()
    with torch.no_grad():
        want = F.cross_entropy(m(xb), yb).item()
    calls = []
    m.register_forward_hook(lambda mod, i, o: calls.append(1))
    got = overfit_check(m, xb, yb, steps=7, lr=0.0)
    assert abs(got - want) < 1e-5, (
        f"with lr=0 the model never changes, so the last loss must equal the loss of the untouched model in train mode ({want:.5f}), "
        f"got {got:.5f}. Use F.cross_entropy on logits, in train mode.")
    assert len(calls) == 7, f"steps=7 must run exactly 7 forward passes (one per step), counted {len(calls)}."


def test_trainable_parameters_change():
    torch.manual_seed(0)
    xb, yb = batch(2)
    m = healthy()
    before = m[-1].weight.detach().clone()
    overfit_check(m, xb, yb, steps=5)
    assert not torch.equal(before, m[-1].weight), "after 5 steps the trainable weights must have changed: call opt.step()."
