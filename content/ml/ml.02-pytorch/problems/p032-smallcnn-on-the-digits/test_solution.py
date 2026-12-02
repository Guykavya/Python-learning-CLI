import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from solution import SmallCNN

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32).reshape(-1, 1, 8, 8)
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def split(seed):
    perm = torch.randperm(len(X_ALL), generator=torch.Generator().manual_seed(seed))
    tr, te = perm[:1400], perm[1400:]
    mu, sd = X_ALL[tr].mean(), X_ALL[tr].std()                      # one scalar mean/std from the TRAINING images
    return (X_ALL[tr] - mu) / sd, Y_ALL[tr], (X_ALL[te] - mu) / sd, Y_ALL[te]


def train_and_test(model, seed, steps=200, batch=32):
    Xtr, ytr, Xte, yte = split(seed)
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=3e-3)
    lf = nn.CrossEntropyLoss()
    model.train()
    for _ in range(steps):
        idx = torch.randint(0, len(Xtr), (batch,), generator=g)
        opt.zero_grad()
        lf(model(Xtr[idx]), ytr[idx]).backward()
        opt.step()
    model.eval()
    with torch.no_grad():
        return (model(Xte).argmax(1) == yte).float().mean().item()


def test_output_shape_and_conv_layers():
    m = SmallCNN()
    out = m(torch.randn(7, 1, 8, 8))
    assert tuple(out.shape) == (7, 10), f"(N, 1, 8, 8) images must give (N, n_classes) = (7, 10) logits, got {tuple(out.shape)}."
    convs = [l for l in m.modules() if isinstance(l, nn.Conv2d)]
    assert len(convs) >= 2, f"a SmallCNN needs at least 2 Conv2d layers, found {len(convs)}."
    assert tuple(SmallCNN(n_classes=3)(torch.randn(2, 1, 8, 8)).shape) == (2, 3), "n_classes must set the size of the output."


def test_parameter_budget_and_channels_argument():
    p = n_params(SmallCNN())
    assert p <= 7000, f"SmallCNN() has {p} parameters; the budget is 7,000 (the chapter's layout has 6,186). Pool before the Linear head."
    small = n_params(SmallCNN(channels=(8, 16)))
    assert small < p, f"channels=(8, 16) should give fewer parameters than (16, 32): {small} vs {p}. Use the channels argument."
    convs = [l for l in SmallCNN(channels=(8, 16)).modules() if isinstance(l, nn.Conv2d)]
    assert [c.out_channels for c in convs[:2]] == [8, 16], "the two convolutions should have channels[0] and channels[1] filters."


def test_dropout_argument_and_eval_determinism():
    m = SmallCNN(dropout=0.3)
    assert any(isinstance(l, nn.Dropout) and l.p == 0.3 for l in m.modules()), "dropout=0.3 must add an nn.Dropout(0.3) layer."
    m.eval()
    x = torch.randn(4, 1, 8, 8)
    with torch.no_grad():
        assert torch.equal(m(x), m(x)), "in eval mode two forward passes must be identical."


def test_digits_accuracy_three_seeds():
    t0 = time.perf_counter()
    for seed in (0, 1, 2):
        torch.manual_seed(seed)
        acc = train_and_test(SmallCNN(), seed)
        assert acc >= 0.80, (
            f"seed {seed}: test accuracy {acc:.3f} < 0.80 after 200 Adam steps. Check the shapes (two conv + pool stages, "
            "then flatten and one Linear), ReLU after each conv, and no activation after the last Linear.")
    assert time.perf_counter() - t0 < 30, "training took too long: keep the model small (the chapter's SmallCNN trains in ~1 s per seed)."
