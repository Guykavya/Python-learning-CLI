import copy
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from solution import train

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32)
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)


def mlp(seed):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 10))


class RecordingLoader:
    """Iterates like a DataLoader and remembers the last batch it handed out."""
    def __init__(self, loader):
        self.loader, self.last = loader, None

    def __iter__(self):
        for xb, yb in self.loader:
            self.last = (xb, yb)
            yield xb, yb

    def __len__(self):
        return len(self.loader)


class CheckingSGD(torch.optim.SGD):
    """Before each step, compares every .grad with a fresh backward pass of the same batch on a copy of the model."""
    def __init__(self, model, rec, lr=0.1):
        super().__init__(model.parameters(), lr=lr)
        self.model, self.rec, self.mismatch = model, rec, []

    def step(self, closure=None):
        xb, yb = self.rec.last
        fresh = copy.deepcopy(self.model)
        fresh.zero_grad()
        nn.CrossEntropyLoss()(fresh(xb), yb).backward()
        for (name, p), q in zip(self.model.named_parameters(), fresh.parameters()):
            if p.grad is None or not torch.allclose(p.grad, q.grad, atol=1e-6):
                self.mismatch.append(name)
        return super().step(closure)


def test_each_step_uses_only_its_own_batch_gradient():
    model = mlp(0)
    rec = RecordingLoader(DataLoader(TensorDataset(X_ALL[:256], Y_ALL[:256]), batch_size=32, shuffle=True,
                                     generator=torch.Generator().manual_seed(0)))
    opt = CheckingSGD(model, rec)
    train(model, rec, opt, epochs=1)
    assert not opt.mismatch, (
        f"at some steps .grad was not the gradient of that batch alone (first bad parameter: {opt.mismatch[0]}). Gradients "
        "ACCUMULATE in .grad: clear them once per batch with optimizer.zero_grad() before backward().")


def test_history_is_floats_without_graphs():
    model = mlp(1)
    loader = DataLoader(TensorDataset(X_ALL[:128], Y_ALL[:128]), batch_size=32)
    h = train(model, loader, torch.optim.SGD(model.parameters(), lr=0.1), epochs=2)
    assert len(h) == 2, f"one history entry per epoch, got {len(h)}."
    assert all(type(v) is float for v in h), (
        f"history holds {[type(v).__name__ for v in h]}: a loss TENSOR keeps every batch's graph alive (bug 10). "
        "Add loss.item() * len(yb) to the running total.")


def test_mean_loss_per_example_and_learning():
    perm = torch.randperm(len(X_ALL), generator=torch.Generator().manual_seed(2))
    tr, te = perm[:1400], perm[1400:]
    model = mlp(2)
    loader = DataLoader(TensorDataset(X_ALL[tr], Y_ALL[tr]), batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(2))
    h = train(model, loader, torch.optim.Adam(model.parameters(), lr=1e-2), epochs=5)
    assert h[-1] < h[0], f"the epoch loss should fall over 5 epochs: {h}."
    assert 0.0 < h[0] < 3.0, f"the first epoch's mean loss per example should be a few tenths to ~2.3, got {h[0]}."
    model.eval()
    with torch.no_grad():
        acc = (model(X_ALL[te]).argmax(1) == Y_ALL[te]).float().mean().item()
    assert acc >= 0.80, f"test accuracy {acc:.3f} < 0.80: with stale gradients piling up, Adam's steps go in the wrong directions."
