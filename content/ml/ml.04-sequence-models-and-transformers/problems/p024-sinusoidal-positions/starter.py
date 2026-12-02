import torch


def sinusoidal(T, C):
    """(T, C) float32: PE[t, 2i] = sin(t / 10000^(2i/C)), PE[t, 2i+1] = cos(t / 10000^(2i/C)). C must be even."""
    return torch.zeros(T, C)                                           # TODO
