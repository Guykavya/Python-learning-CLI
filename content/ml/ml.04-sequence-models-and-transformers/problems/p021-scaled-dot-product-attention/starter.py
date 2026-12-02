import math

import torch


def attention(q, k, v, mask=None):
    """q: (..., T_q, d), k: (..., T_k, d), v: (..., T_k, d_v). mask: bool, broadcastable to (..., T_q, T_k), True = may attend.
    Returns (..., T_q, d_v)."""
    T_k = k.shape[-2]
    w = torch.full(q.shape[:-1] + (T_k,), 1.0 / T_k, dtype=q.dtype)     # TODO: uniform weights are not attention
    return w @ v
