import torch
import torch.nn.functional as F


def overfit_check(model, xb, yb, steps=100, lr=1e-2):
    """Train on ONE batch for `steps` Adam steps; return the last loss as a float."""
    loss = F.cross_entropy(model(xb), yb)
    return 0.0                                     # TODO: the training loop, then loss.item()
