## Approach

Broadcast a column of positions against a row of frequencies to get every angle at once, then interleave sines and cosines with step-2
slicing. Because each column pair is `(sin(ω t), cos(ω t))`, moving from position `t` to `t + k` is a **rotation** by angle `ω k` in that
pair's plane, the same for every `t`. That is why the dot product of two positions depends only on their offset, and why a linear layer
can, in principle, learn to attend "k positions back".

## Code

```python

import torch


def sinusoidal(T, C):
    """(T, C) float32: PE[t, 2i] = sin(t / 10000^(2i/C)), PE[t, 2i+1] = cos(t / 10000^(2i/C)). C must be even."""
    pos = torch.arange(T)[:, None].float()                            # (T, 1)
    i = torch.arange(0, C, 2).float()                                 # 0, 2, 4, ...: the even column indices 2i
    angle = pos / (10000 ** (i / C))                                  # (T, C/2)
    pe = torch.zeros(T, C)
    pe[:, 0::2] = torch.sin(angle)
    pe[:, 1::2] = torch.cos(angle)
    return pe
```

## Complexity

O(T · C) time and memory; computed once and stored (as a buffer, not a parameter).

## Another way

A **learned** position table, `nn.Embedding(block_size, C)` indexed by `torch.arange(T)` (the chapter's GPT uses this), is simpler and
works as well in practice, but cannot extrapolate past `block_size`. **Rotary embeddings** (RoPE), used by most modern models, apply the
same rotation idea directly to the queries and keys instead of adding a vector to the input.
