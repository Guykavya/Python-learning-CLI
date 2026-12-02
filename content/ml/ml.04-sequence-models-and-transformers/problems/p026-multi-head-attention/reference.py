import math

import torch
import torch.nn.functional as F
from torch import nn


def split_heads(x, n_heads):
    """(B, T, C) -> (B, n_heads, T, C // n_heads)."""
    B, T, C = x.shape
    return x.view(B, T, n_heads, C // n_heads).transpose(1, 2)


def merge_heads(x):
    """(B, h, T, d) -> (B, T, h * d): the heads concatenated along the last axis."""
    B, h, T, d = x.shape
    return x.transpose(1, 2).contiguous().view(B, T, h * d)


class MultiHeadAttention(nn.Module):
    def __init__(self, C, n_heads, causal=True):
        super().__init__()
        assert C % n_heads == 0, "model width must be divisible by the number of heads"
        self.h, self.d, self.causal = n_heads, C // n_heads, causal
        self.qkv = nn.Linear(C, 3 * C)                                # q, k, v for ALL heads in one matmul
        self.proj = nn.Linear(C, C)                                   # mixes the heads after concatenation

    def forward(self, x, return_weights=False):
        B, T, C = x.shape
        q, k, v = self.qkv(x).split(C, dim=2)                         # three (B, T, C)
        q, k, v = (split_heads(t, self.h) for t in (q, k, v))         # (B, h, T, d)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d)          # (B, h, T, T)
        if self.causal:
            allowed = torch.tril(torch.ones(T, T, dtype=torch.bool))
            scores = scores.masked_fill(~allowed, float("-inf"))
        w = F.softmax(scores, dim=-1)
        y = self.proj(merge_heads(w @ v))                             # (B, T, C)
        return (y, w) if return_weights else y
