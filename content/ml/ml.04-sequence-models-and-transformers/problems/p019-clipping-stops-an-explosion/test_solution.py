import math

import pytest
import torch
from torch import nn

from solution import train_steps


class TinyLM(nn.Module):
    def __init__(self, V=12, D=8, H=32):
        super().__init__()
        self.emb = nn.Embedding(V, D)
        self.rnn = nn.RNN(D, H, batch_first=True, nonlinearity="relu")
        self.out = nn.Linear(H, V)

    def forward(self, x):
        return self.out(self.rnn(self.emb(x))[0])


def exploding_setup(seed, factor=3.0):
    torch.manual_seed(seed)
    m = TinyLM()
    with torch.no_grad():
        m.rnn.weight_hh_l0.mul_(factor)
    g = torch.Generator().manual_seed(seed)
    x = torch.randint(0, 12, (16, 40), generator=g)
    y = torch.randint(0, 12, (16, 40), generator=g)
    return m, x, y


def test_returns_one_float_per_step():
    m, x, y = exploding_setup(0, factor=1.0)
    losses = train_steps(m, x, y, steps=7)
    assert len(losses) == 7 and all(isinstance(v, float) for v in losses), "return a list of `steps` Python floats (loss.item())."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_without_clipping_the_loss_explodes(seed):
    m, x, y = exploding_setup(seed)
    losses = train_steps(m, x, y)
    assert len(losses) == 50, "do not stop early: return all 50 values, inf and nan included."
    assert not all(math.isfinite(v) for v in losses), (
        f"seed {seed}: with recurrent weights x3 and no clipping, plain SGD should blow up (inf/nan). Did you clip when clip is None?")


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_clipping_keeps_training_finite_and_working(seed):
    m, x, y = exploding_setup(seed)
    losses = train_steps(m, x, y, clip=1.0)
    bad = [i for i, v in enumerate(losses) if not math.isfinite(v)]
    assert not bad, (f"seed {seed}: the loss became inf/nan at step {bad[0]} even with clip=1.0. Call clip_grad_norm_ on ALL "
                     "parameters between backward() and step().")
    assert losses[-1] < losses[0], f"seed {seed}: with clipping the loss must fall ({losses[0]:.2f} -> {losses[-1]:.2f})."


def test_one_clipped_sgd_step_moves_the_parameters_at_most_lr_times_clip():
    m, x, y = exploding_setup(1)
    before = torch.cat([p.detach().flatten().clone() for p in m.parameters()])
    train_steps(m, x, y, steps=1, lr=0.1, clip=1.0)
    after = torch.cat([p.detach().flatten() for p in m.parameters()])
    moved = (after - before).norm().item()
    assert moved <= 0.1 * 1.0 + 1e-4, f"one SGD step moved the parameters by {moved:.3g}; with lr=0.1 and clip=1.0 it is at most 0.1."
