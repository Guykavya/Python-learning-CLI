import numpy as np
import torch
import torch.nn.functional as F


def mixup(x, y, n_classes, alpha, rng):
    lam = float(rng.beta(alpha, alpha))
    perm = torch.from_numpy(rng.permutation(len(x))).long()
    x_mix = lam * x + (1 - lam) * x[perm]
    oh = F.one_hot(y, n_classes).to(x.dtype if x.is_floating_point() else torch.float32)
    y_soft = lam * oh + (1 - lam) * oh[perm]
    return x_mix, y_soft, lam, perm


def soft_cross_entropy(logits, targets):
    return -(targets * F.log_softmax(logits, dim=1)).sum(dim=1).mean()
