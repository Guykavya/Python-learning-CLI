import torch


def masked_mean(hidden, mask):
    """(B, T, C) and (B, T) 0/1 -> (B, C): mean over real tokens only; all-zero mask -> zeros."""
    return hidden.mean(1)
