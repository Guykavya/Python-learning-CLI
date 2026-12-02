import math

import torch
import torch.nn.functional as F
from torch import nn


def split_heads(x, n_heads):
    """(B, T, C) -> (B, n_heads, T, C // n_heads)."""
    B, T, C = x.shape
    return x.reshape(B, n_heads, T, C // n_heads)                     # TODO: this scrambles time and features


def merge_heads(x):
    """(B, h, T, d) -> (B, T, h * d): the heads concatenated along the last axis."""
    B, h, T, d = x.shape
    return x.reshape(B, T, h * d)                                     # TODO


class MultiHeadAttention(nn.Module):
    def __init__(self, C, n_heads, causal=True):
        super().__init__()
        assert C % n_heads == 0, "model width must be divisible by the number of heads"
        self.h, self.d, self.causal = n_heads, C // n_heads, causal
        self.qkv = nn.Linear(C, 3 * C)
        self.proj = nn.Linear(C, C)

    def forward(self, x, return_weights=False):
        B, T, C = x.shape
        y = self.proj(x)                                              # TODO: attention per head
        w = torch.zeros(B, self.h, T, T, dtype=x.dtype)
        return (y, w) if return_weights else y
