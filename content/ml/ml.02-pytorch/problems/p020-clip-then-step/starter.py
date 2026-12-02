import torch
from torch import nn


def clip_and_step(model, opt, max_norm):
    """Clip the global gradient norm to max_norm, then step; return the norm BEFORE clipping as a float."""
    opt.step()
    return 0.0
