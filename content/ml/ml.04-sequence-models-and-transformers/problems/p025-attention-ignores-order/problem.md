# Attention ignores order

Chapter sections 6.6 and 6.7. Self-attention without positions is **permutation-equivariant**: shuffle the input tokens and every token
gets exactly the same output as before, only in its new place. Positions and the causal mask both break this symmetry.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. You do **not** need any of the random numbers:
reason about which outputs must be equal. Do not run it first.

```python
import math

import torch
import torch.nn.functional as F
from torch import nn


class SelfAttention(nn.Module):
    """The chapter's single head. x: (B, T, C) -> (B, T, d)."""
    def __init__(self, C, d, causal=False):
        super().__init__()
        self.Wq, self.Wk, self.Wv = nn.Linear(C, d, bias=False), nn.Linear(C, d, bias=False), nn.Linear(C, d, bias=False)
        self.causal, self.d = causal, d

    def forward(self, x):
        B, T, C = x.shape
        q, k, v = self.Wq(x), self.Wk(x), self.Wv(x)
        scores = q @ k.transpose(-2, -1) / math.sqrt(self.d)
        if self.causal:
            mask = torch.tril(torch.ones(T, T, dtype=torch.bool))
            scores = scores.masked_fill(~mask, float("-inf"))
        return F.softmax(scores, dim=-1) @ v


torch.manual_seed(0)
att = SelfAttention(8, 4)
x = torch.randn(1, 4, 8)                                  # 4 tokens, no positions
perm = torch.tensor([2, 0, 3, 1])                         # the shuffled input is x[2], x[0], x[3], x[1]
y = att(x)[0]
y_perm = att(x[:, perm])[0]
for i in range(4):
    print("shuffled row", i, "equals rows of y:", [bool(torch.allclose(y_perm[i], y[j], atol=1e-6)) for j in range(4)])
print("y_perm == y[perm]:", bool(torch.allclose(y_perm, y[perm], atol=1e-6)))

pos = torch.randn(4, 8)                                   # a position table (random here, learned in a real model)
y2, y2_perm = att(x + pos)[0], att(x[:, perm] + pos)[0]
print("with positions, y_perm == y[perm]:", bool(torch.allclose(y2_perm, y2[perm], atol=1e-6)))

att.causal = True                                         # same weights, causal mask on
yc, yc_perm = att(x)[0], att(x[:, perm])[0]
print("causal, y_perm == y[perm]:", bool(torch.allclose(yc_perm, yc[perm], atol=1e-6)))
print("causal, shuffled row 3 equals the NON-causal y[1]:", bool(torch.allclose(yc_perm[3], y[1], atol=1e-6)))
```

Assume that different random input rows always give different outputs (they do here), so two outputs are equal only when the reasoning
says they must be. `bool(...)` prints `True` or `False`; a list of them prints like `[False, True, False, False]`.

## Example

With `perm = torch.tensor([1, 0, 2, 3])` (swap the first two tokens), shuffled row 0 is token 1, so it would equal `y[1]`:
`[False, True, False, False]`.

## After you answer

Why does a model with a causal mask but **no** positional encoding still know something about order? (Look at the last two lines.)
