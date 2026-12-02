import copy
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from torch import nn

from solution import adapt, freeze_features, train_mode

DATA = np.load(Path(__file__).parent / "fixtures" / "digits.npz")
X_ALL = torch.tensor(DATA["X"] / 16.0, dtype=torch.float32).reshape(-1, 1, 8, 8)
X_ALL = (X_ALL - X_ALL.mean()) / X_ALL.std()
Y_ALL = torch.tensor(DATA["y"], dtype=torch.long)

def conv_block(c_in, c_out, pool=False):
    layers = [nn.Conv2d(c_in, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU()]
    if pool:
        layers.append(nn.MaxPool2d(2))
    return nn.Sequential(*layers)


class SmallCNN(nn.Module):
    """The chapter's SmallCNN (section 4.1): features = two conv blocks; head = global pool, Flatten, Dropout, Linear."""
    def __init__(self, n_classes=10, channels=(16, 32), dropout=0.2):
        super().__init__()
        c1, c2 = channels
        self.features = nn.Sequential(conv_block(1, c1, pool=True), conv_block(c1, c2))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Dropout(dropout), nn.Linear(c2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))


def pretrained():
    """The source task: digits 0-4, 150 Adam steps. Plays the role of an ImageNet model."""
    torch.manual_seed(0)
    keep = Y_ALL < 5
    X, y = X_ALL[keep], Y_ALL[keep]
    m = SmallCNN(n_classes=5)
    opt = torch.optim.Adam(m.parameters(), lr=1e-2)
    g = torch.Generator().manual_seed(0)
    m.train()
    for _ in range(150):
        idx = torch.randint(0, len(X), (32,), generator=g)
        opt.zero_grad()
        F.cross_entropy(m(X[idx]), y[idx]).backward()
        opt.step()
    return m


SOURCE = pretrained()


def fresh():
    return copy.deepcopy(SOURCE)


def test_new_head_has_the_right_size_and_is_new():
    m = fresh()
    old_head = m.head[-1]
    out = adapt(m, 7, freeze=False)
    assert out is m, "adapt must return the same model object it was given (modified in place)."
    lin = m.head[-1]
    assert isinstance(lin, nn.Linear) and lin is not old_head, "model.head[-1] must be a NEW nn.Linear."
    assert (lin.in_features, lin.out_features) == (32, 7), f"the new head must be Linear(32, 7), got Linear({lin.in_features}, {lin.out_features})."
    assert isinstance(m.head[0], nn.AdaptiveAvgPool2d) and isinstance(m.head[2], nn.Dropout), "only the last layer of the head is replaced."
    for k, v in SOURCE.features.state_dict().items():
        assert torch.equal(v, m.features.state_dict()[k]), f"adapt must not change the pretrained features ({k} changed)."
    m.eval()
    assert tuple(m(torch.randn(3, 1, 8, 8)).shape) == (3, 7), "the adapted model must output (N, n_classes)."


def test_freeze_flags():
    m = adapt(fresh(), 5, freeze=True)
    assert all(not p.requires_grad for p in m.features.parameters()), "with freeze=True every features parameter needs requires_grad=False."
    assert all(p.requires_grad for p in m.head.parameters()), "the head must stay trainable."
    n = sum(p.numel() for p in m.parameters() if p.requires_grad)
    assert n == 32 * 5 + 5, f"only the new head (165 parameters) should be trainable, found {n}."
    m2 = adapt(fresh(), 5, freeze=False)
    assert all(p.requires_grad for p in m2.parameters()), "with freeze=False everything stays trainable."
    m3 = freeze_features(fresh())
    assert m3 is not None and all(not p.requires_grad for p in m3.features.parameters()), "freeze_features must freeze model.features and return the model."


def test_train_mode_switches_only_batchnorm():
    m = adapt(fresh(), 5, freeze=True)
    m.eval()
    train_mode(m, bn_fixed=True)
    bns = [l for l in m.modules() if isinstance(l, nn.BatchNorm2d)]
    assert m.training, "train_mode must put the model in train mode."
    assert bns and all(not b.training for b in bns), "with bn_fixed=True every BatchNorm layer must be in eval mode."
    assert m.head[2].training, "dropout must stay in train mode; only batch norm is fixed."
    train_mode(m, bn_fixed=False)
    assert all(l.training for l in m.modules()), "with bn_fixed=False every layer is in train mode."


def test_one_step_changes_the_head_only():
    m = adapt(fresh(), 5, freeze=True)
    before = copy.deepcopy(m.features.state_dict())
    head_before = m.head[-1].weight.detach().clone()
    opt = torch.optim.Adam([p for p in m.parameters() if p.requires_grad], lr=1e-2)
    keep = Y_ALL >= 5
    xb, yb = X_ALL[keep][:32], Y_ALL[keep][:32] - 5
    train_mode(m, bn_fixed=True)
    opt.zero_grad()
    F.cross_entropy(m(xb), yb).backward()
    opt.step()
    assert not torch.equal(head_before, m.head[-1].weight), "the head must have learned something in one step."
    for k, v in m.features.state_dict().items():
        assert torch.equal(v, before[k]), (
            f"the frozen extractor changed ({k}). requires_grad=False keeps the weights; the batch-norm running statistics also need "
            "eval mode: train_mode(model, bn_fixed=True).")
