from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from solution import fit

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32)
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)


def split(seed):
    perm = torch.randperm(len(X_ALL), generator=torch.Generator().manual_seed(seed))
    tr, te = perm[:1400], perm[1400:]
    mu, sd = X_ALL[tr].mean(0), X_ALL[tr].std(0).clamp_min(0.1)     # border pixels are 0 in training: avoid dividing by ~0
    return (X_ALL[tr] - mu) / sd, Y_ALL[tr], (X_ALL[te] - mu) / sd, Y_ALL[te]


def mlp(seed):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 10))


def val_loss(model, X, y):
    model.eval()
    with torch.no_grad():
        return nn.functional.cross_entropy(model(X), y).item()


def test_history_format_without_patience():
    Xtr, ytr, Xte, yte = split(0)
    tl = DataLoader(TensorDataset(Xtr, ytr), batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(0))
    vl = DataLoader(TensorDataset(Xte, yte), batch_size=128)
    h = fit(mlp(0), tl, vl, epochs=3)
    assert isinstance(h, list) and len(h) == 3, f"without patience all 3 epochs run: history should have 3 entries, got {len(h) if isinstance(h, list) else h}."
    assert [e["epoch"] for e in h] == [1, 2, 3], "epochs are counted from 1."
    for e in h:
        assert set(e) >= {"epoch", "train_loss", "val_loss", "val_acc"}, f"each entry needs epoch, train_loss, val_loss, val_acc; got {sorted(e)}."
        assert isinstance(e["val_loss"], float) and 0.0 <= e["val_acc"] <= 1.0, "val_loss is a float and val_acc a share in [0, 1]."
    assert h[-1]["train_loss"] < h[0]["train_loss"], "the training loss should fall over 3 epochs: is the optimiser stepping?"


def test_digits_accuracy_three_seeds():
    for seed in (0, 1, 2):
        Xtr, ytr, Xte, yte = split(seed)
        tl = DataLoader(TensorDataset(Xtr, ytr), batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(seed))
        vl = DataLoader(TensorDataset(Xte, yte), batch_size=128)
        model = mlp(seed)
        h = fit(model, tl, vl, epochs=10, lr=3e-3, patience=3)             # at most 10 * 22 = 220 steps
        model.eval()
        with torch.no_grad():
            acc = (model(Xte).argmax(1) == yte).float().mean().item()
        assert acc >= 0.80, f"seed {seed}: held-out accuracy {acc:.3f} < 0.80 after fit. Check the five steps of the training loop."


def test_restores_best_weights_and_stops_after_patience():
    Xtr, ytr, _, _ = split(3)
    X_val, y_val = Xtr[:300], (ytr[:300] + 1) % 10                  # labels shifted: the better the model fits, the worse this loss
    tl = DataLoader(TensorDataset(Xtr, ytr), batch_size=64, shuffle=True, generator=torch.Generator().manual_seed(3))
    vl = DataLoader(TensorDataset(X_val, y_val), batch_size=128)
    model = mlp(3)
    h = fit(model, tl, vl, epochs=12, lr=3e-3, patience=2)
    losses = [e["val_loss"] for e in h]
    best_i = int(np.argmin(losses))
    assert len(h) < 12, f"the validation loss keeps getting worse, so early stopping should stop before 12 epochs; ran {len(h)}."
    assert len(h) == best_i + 1 + 2, (
        f"with patience=2 training must stop exactly 2 epochs after the best epoch ({best_i + 1}), so {best_i + 3} epochs; ran {len(h)}. "
        "Count epochs without improvement and reset the count at each improvement.")
    final = val_loss(model, X_val, y_val)
    assert abs(final - losses[best_i]) < 1e-4, (
        f"the returned model has validation loss {final:.4f}, but the best epoch had {losses[best_i]:.4f}: keep a COPY of the state_dict "
        "at the best epoch ({k: v.clone()}) and load it before returning. A plain model.state_dict() is a view that keeps changing.")
