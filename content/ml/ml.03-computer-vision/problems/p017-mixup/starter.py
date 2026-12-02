import numpy as np
import torch
import torch.nn.functional as F


def mixup(x, y, n_classes, alpha, rng):
    """Return (x_mix, y_soft, lam, perm); rng is a numpy.random.Generator."""
    perm = torch.arange(len(x))
    y_soft = F.one_hot(y, n_classes).float()
    return x.clone(), y_soft, 1.0, perm                  # TODO: draw lam and perm, mix images and one-hot labels


def soft_cross_entropy(logits, targets):
    """Mean over the batch of -sum(targets * log_softmax(logits))."""
    return torch.tensor(0.0)                             # TODO
