import numpy as np
import torch


def to_batch(X):
    """uint8 (N, 64) array with values 0..16 -> float32 tensor (N, 1, 8, 8) with values in [0, 1]."""
    # 1. make a float32 tensor from X (a copy, or a view you never write into)
    # 2. divide by 16
    # 3. reshape to (N, 1, 8, 8): batch, channel, height, width
    return torch.zeros(len(X), 64)
