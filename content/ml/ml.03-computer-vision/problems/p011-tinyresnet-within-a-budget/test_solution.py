import time
from pathlib import Path

import numpy as np
import torch
from torch import nn

from solution import ResBlock, TinyResNet

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32).reshape(-1, 1, 8, 8)
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)


def n_params(m):
    return sum(p.numel() for p in m.parameters())


def blocks(m):
    return [b for b in m.modules() if isinstance(b, ResBlock)]


def train_and_test(model, seed, steps=150, batch=32):
    perm = torch.randperm(len(X_ALL), generator=torch.Generator().manual_seed(seed))
    tr, te = perm[:1400], perm[1400:]
    mu, sd = X_ALL[tr].mean(), X_ALL[tr].std()
    Xtr, ytr, Xte, yte = (X_ALL[tr] - mu) / sd, Y_ALL[tr], (X_ALL[te] - mu) / sd, Y_ALL[te]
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


def test_output_shapes_for_two_image_sizes():
    m = TinyResNet()
    for size in (8, 16):
        out = m(torch.randn(2, 1, size, size))
        assert tuple(out.shape) == (2, 10), (
            f"a (2, 1, {size}, {size}) input must give (2, 10) logits, got {tuple(out.shape)}. "
            "Use AdaptiveAvgPool2d(1) before the Linear so any image size works.")
    assert tuple(TinyResNet(n_classes=3)(torch.randn(2, 1, 8, 8)).shape) == (2, 3), "n_classes must set the output size."


def test_parameter_budget():
    p = n_params(TinyResNet())
    assert p <= 20000, f"TinyResNet() has {p:,} parameters; the budget is 20,000 (the chapter's layout has 19,706)."


def test_it_is_residual():
    m = TinyResNet()
    bs = blocks(m)
    assert len(bs) >= 2, f"TinyResNet() should contain at least two ResBlock modules, found {len(bs)}."
    strided = [b for b in bs if any(isinstance(c, nn.Conv2d) and c.stride == (2, 2) for c in b.modules())]
    assert strided, "one ResBlock must down-sample with stride 2 (and project its shortcut with a 1x1 conv)."
    assert len(blocks(TinyResNet(blocks_per_stage=2))) > len(bs), "blocks_per_stage=2 must add ResBlocks."
    assert any(isinstance(l, nn.AdaptiveAvgPool2d) for l in m.head.modules()), "the head should start with AdaptiveAvgPool2d(1)."


def test_digits_accuracy_three_seeds():
    t0 = time.perf_counter()
    for seed in (0, 1, 2):
        torch.manual_seed(seed)
        acc = train_and_test(TinyResNet(), seed)
        assert acc >= 0.85, (
            f"seed {seed}: test accuracy {acc:.3f} < 0.85 after 150 Adam steps. Check the ReLU after each addition, BatchNorm after "
            "every conv, the shortcut, and that the last layer returns logits (no softmax).")
    assert time.perf_counter() - t0 < 40, "training took too long: stay with the small layout (widths 16 and 32)."
