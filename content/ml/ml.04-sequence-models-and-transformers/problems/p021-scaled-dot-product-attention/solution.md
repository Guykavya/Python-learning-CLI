## Approach

Three lines and one rule: transposing only the last two axes of `k` makes the same code work for one head `(B, T, d)` and many heads
`(B, h, T, d)`, because matrix multiplication batches over all leading axes. The mask is applied to the scores, before the softmax, so
masked keys get weight exactly 0 and the remaining weights still sum to 1.

## Code

```python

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
```

## Complexity

O(... · T_q · T_k · (d + d_v)) time and an `(..., T_q, T_k)` score matrix in memory: the `T²` cost of chapter section 6.9.

## Another way

`F.scaled_dot_product_attention(q, k, v, attn_mask=mask)` (or `is_causal=True`) computes the same thing and, on a GPU, uses fused
kernels (FlashAttention) that never store the full `T × T` matrix. A float mask is also accepted there: it is **added** to the scores,
with `-inf` for forbidden positions.
