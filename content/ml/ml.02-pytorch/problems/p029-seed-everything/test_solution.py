import random

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from solution import seed_everything


def snapshot(seed):
    seed_everything(seed)
    r = random.random()
    n = float(np.random.rand())
    t = torch.rand(1).item()
    w = nn.Linear(6, 3).weight.detach().clone()
    first = next(iter(DataLoader(TensorDataset(torch.arange(40)), batch_size=8, shuffle=True)))[0].tolist()
    return r, n, t, w, first


def test_python_random_seeded():
    a, b = snapshot(5), snapshot(5)
    assert a[0] == b[0], "Python's random module is not seeded: random.seed(seed)."


def test_numpy_seeded():
    a, b = snapshot(5), snapshot(5)
    assert a[1] == b[1], "NumPy's global generator is not seeded: np.random.seed(seed)."


def test_torch_init_and_shuffle_seeded():
    a, b = snapshot(5), snapshot(5)
    assert a[2] == b[2], "torch's global generator is not seeded: torch.manual_seed(seed)."
    assert torch.equal(a[3], b[3]), "the same seed must give the same initial weights of a new nn.Linear."
    assert a[4] == b[4], "the same seed must give the same first shuffled batch of a DataLoader without a generator."


def test_different_seeds_differ():
    a, c = snapshot(5), snapshot(6)
    assert a[0] != c[0] and a[1] != c[1] and a[2] != c[2], "seeds 5 and 6 gave equal draws: use the seed argument, not a constant."
    assert not torch.equal(a[3], c[3]), "different seeds should give different initial weights."
