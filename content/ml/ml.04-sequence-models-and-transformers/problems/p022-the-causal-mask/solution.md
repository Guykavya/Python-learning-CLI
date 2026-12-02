## Approach

The mask is the lower triangle: query `i` sees keys `0 … i`. Forbidden scores become `-inf`, so after the softmax their weights are
exactly 0 and each row still sums to 1. Then output `t` is a weighted average of values `0 … t` only, which is why changing token
`t + 1` cannot change it.

## Code

```python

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
```

## Complexity

The same as unmasked attention: O(B · T² · d). Half of the score matrix is computed and then thrown away; fused kernels
(`F.scaled_dot_product_attention(..., is_causal=True)`) skip that half.

## Another way

`torch.triu(torch.ones(T, T, dtype=torch.bool), diagonal=1)` is the **forbidden** pattern (`nn.MultiheadAttention`'s convention:
`True` = not allowed). Both conventions exist in PyTorch, which is exactly how masks get inverted by accident: always test causality
by perturbing the future, never by reading the mask.
