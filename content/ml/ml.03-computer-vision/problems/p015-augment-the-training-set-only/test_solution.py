from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from solution import DigitsDataset, evaluate

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32).reshape(-1, 1, 8, 8)
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)
X_TR, Y_TR, X_VA, Y_VA = X_ALL[:1400], Y_ALL[:1400], X_ALL[1400:], Y_ALL[1400:]


def trained_model():
    torch.manual_seed(0)
    m = nn.Sequential(nn.Conv2d(1, 8, 3, padding=1), nn.BatchNorm2d(8), nn.ReLU(), nn.Flatten(), nn.Dropout(0.5), nn.Linear(512, 10))
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    g = torch.Generator().manual_seed(0)
    m.train()
    for _ in range(60):
        idx = torch.randint(0, len(X_TR), (32,), generator=g)
        opt.zero_grad()
        F.cross_entropy(m(X_TR[idx]), Y_TR[idx]).backward()
        opt.step()
    return m                                    # still in TRAIN mode, as after any training loop


def test_validation_items_are_the_stored_images():
    val = DigitsDataset(X_VA, Y_VA, train=False, seed=0)
    for i in (0, 1, 50):
        for _ in range(3):
            x, y = val[i]
            assert torch.equal(x, X_VA[i]), (
                f"validation item {i} must be exactly the stored image on every read; it was changed. Augment only when self.train is True.")
            assert y == int(Y_VA[i]), "the label must not change."


def test_training_items_are_still_augmented_and_reproducible():
    a = DigitsDataset(X_TR, Y_TR, train=True, seed=3)
    b = DigitsDataset(X_TR, Y_TR, train=True, seed=3)
    reads_a = [a[0][0] for _ in range(30)]
    reads_b = [b[0][0] for _ in range(30)]
    distinct = {tuple(r.flatten().tolist()) for r in reads_a}
    assert len(distinct) > 1, "training items must still be randomly shifted: 30 reads of item 0 gave one version only."
    assert all(r.shape == (1, 8, 8) for r in reads_a), "a training item must keep the shape (1, 8, 8)."
    assert all(torch.equal(p, q) for p, q in zip(reads_a, reads_b)), "two training datasets with the same seed must give the same sequence of reads."


def test_evaluate_twice_gives_the_same_eval_mode_accuracy():
    m = trained_model()
    val = DigitsDataset(X_VA, Y_VA, train=False, seed=0)
    first, second = evaluate(m, val), evaluate(m, val)
    assert isinstance(first, float), f"evaluate must return a float, got {type(first).__name__}."
    assert first == second, (
        f"evaluate returned {first:.4f} and then {second:.4f} without any training in between. Validation must not be augmented, and "
        "the model must be in eval mode (dropout off).")
    m.eval()
    with torch.no_grad():
        want = (m(X_VA).argmax(1) == Y_VA).sum().item() / len(Y_VA)
    assert abs(first - want) < 1e-9, f"evaluate gave {first:.4f}, the model in eval mode on the clean images scores {want:.4f}."


def test_evaluate_leaves_batchnorm_statistics_alone():
    m = trained_model()
    bn = m[1]
    before = (bn.running_mean.clone(), bn.running_var.clone())
    evaluate(m, DigitsDataset(X_VA, Y_VA, train=False, seed=0))
    assert torch.equal(bn.running_mean, before[0]) and torch.equal(bn.running_var, before[1]), (
        "evaluating changed the batch-norm running statistics: the model was in train mode. Call model.eval() first.")
