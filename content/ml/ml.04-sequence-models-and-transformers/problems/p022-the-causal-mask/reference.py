import math

import torch


def causal_mask(T):
    """(T, T) bool: True where query i may look at key j, i.e. j <= i."""
    return torch.tril(torch.ones(T, T, dtype=torch.bool))


def causal_self_attention(x, Wq, Wk, Wv):
    """x: (B, T, C); Wq, Wk, Wv: (C, d). Returns (out (B, T, d), weights (B, T, T))."""
    q, k, v = x @ Wq, x @ Wk, x @ Wv
    T = x.shape[1]
    scores = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])
    scores = scores.masked_fill(~causal_mask(T), float("-inf"))
    w = torch.softmax(scores, dim=-1)
    return w @ v, w
