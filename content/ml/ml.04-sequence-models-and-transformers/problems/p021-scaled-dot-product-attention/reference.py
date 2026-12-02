import math

import torch


def attention(q, k, v, mask=None):
    """q: (..., T_q, d), k: (..., T_k, d), v: (..., T_k, d_v). mask: bool, broadcastable to (..., T_q, T_k), True = may attend.
    Returns (..., T_q, d_v)."""
    scores = q @ k.transpose(-2, -1) / math.sqrt(q.shape[-1])         # (..., T_q, T_k)
    if mask is not None:
        scores = scores.masked_fill(~mask, float("-inf"))            # forbidden -> -inf -> weight exactly 0
    w = torch.softmax(scores, dim=-1)                                # each row sums to 1
    return w @ v
