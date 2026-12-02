import math

import torch


def causal_mask(T):
    """(T, T) bool: True where query i may look at key j, i.e. j <= i."""
    return torch.ones(T, T, dtype=torch.bool)                          # TODO: only j <= i is allowed


def causal_self_attention(x, Wq, Wk, Wv):
    """x: (B, T, C); Wq, Wk, Wv: (C, d). Returns (out (B, T, d), weights (B, T, T))."""
    q, k, v = x @ Wq, x @ Wk, x @ Wv
    scores = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])
    w = torch.softmax(scores, dim=-1)                                  # TODO: apply causal_mask before the softmax
    return w @ v, w
