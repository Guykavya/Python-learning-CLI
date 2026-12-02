import copy

import torch
from torch import nn


def can_overfit(model, xb, yb, steps=200, lr=1e-2, threshold=0.05):
    m = copy.deepcopy(model)
    m.train()
    opt = torch.optim.Adam(m.parameters(), lr=lr)
    for _ in range(steps):
        opt.zero_grad()
        loss = nn.functional.cross_entropy(m(xb), yb)
        if loss.item() < threshold:
            return True
        loss.backward()
        opt.step()
    return False
