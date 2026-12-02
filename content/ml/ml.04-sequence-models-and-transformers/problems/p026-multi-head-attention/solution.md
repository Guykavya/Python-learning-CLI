## Approach

One `Linear(C, 3C)` computes queries, keys and values for all heads; `split` cuts them apart; `view` + `transpose` moves the heads into a
batch-like axis so that one batched matrix product does every head at once; `merge_heads` undoes it; `proj` mixes the heads. Head `j`
uses only rows `j·d … (j+1)·d - 1` of each of `W_q`, `W_k`, `W_v`, which is exactly "single-head attention on a slice".

## Code

```python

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
```

## Complexity

The same as one head of width `C`: O(B · T · C²) for the projections and O(B · T² · C) for the scores. Splitting into heads costs
nothing extra; it only changes which numbers are multiplied together.

## Another way

`nn.MultiheadAttention(C, h, batch_first=True)` stores the same two layers as `in_proj_weight`/`in_proj_bias` and `out_proj`, with the
**opposite** mask convention (`True` = forbidden). `einops.rearrange(x, "b t (h d) -> b h t d", h=h)` is a readable spelling of
`split_heads` used in many code bases.
