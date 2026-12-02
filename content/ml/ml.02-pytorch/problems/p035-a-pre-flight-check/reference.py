import math

import torch
from torch import nn


def preflight(model, loader, n_classes):
    flags = []
    xb, yb = next(iter(loader))
    labels_ok = (not yb.is_floating_point()) and int(yb.min()) >= 0 and int(yb.max()) < n_classes
    if not labels_ok:
        flags.append("label_range")
    if len(yb) > 1 and len(torch.unique(yb)) == 1:
        flags.append("single_class")
    x = xb.float()
    if abs(x.mean().item()) > 5 or x.std().item() > 5:
        flags.append("unnormalised")
    if labels_ok:
        model.train()
        model.zero_grad()
        loss = nn.functional.cross_entropy(model(xb), yb.long())
        if abs(loss.item() - math.log(n_classes)) > 1.0:
            flags.append("initial_loss")
        loss.backward()
        if any(p.requires_grad and p.grad is None for p in model.parameters()):
            flags.append("no_grad")
        model.zero_grad()
    return flags
