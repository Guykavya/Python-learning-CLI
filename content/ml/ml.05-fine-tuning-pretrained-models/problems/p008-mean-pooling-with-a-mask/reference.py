import torch


def masked_mean(hidden, mask):
    """(B, T, C) and (B, T) 0/1 -> (B, C): mean over real tokens only; all-zero mask -> zeros."""
    m = mask.to(hidden.dtype).unsqueeze(-1)
    return (hidden * m).sum(1) / m.sum(1).clamp(min=1)
