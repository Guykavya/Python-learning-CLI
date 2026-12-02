import numpy as np
import torch


def to_batch(X):
    t = torch.tensor(X, dtype=torch.float32) / 16.0
    return t.reshape(len(X), 1, 8, 8)
