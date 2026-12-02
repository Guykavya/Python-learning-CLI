import math

import torch
from torch import nn


def preflight(model, loader, n_classes):
    """Checks on the first batch; returns a list of flags among
    "label_range", "single_class", "unnormalised", "initial_loss", "no_grad"."""
    flags = []
    xb, yb = next(iter(loader))
    # ...
    return flags
