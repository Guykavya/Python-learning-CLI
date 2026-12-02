# Count GPT's parameters

Chapter section 7.3. Where do a transformer's parameters live? This is the chapter's GPT with its `forward` methods left out (they hold
no parameters), for `V = 50`, `block_size = 16`, `C = 32`, 2 heads and 2 layers.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import math

import torch
import torch.nn.functional as F
from torch import nn


class CausalSelfAttention(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        self.h, self.d = n_heads, C // n_heads
        self.qkv, self.proj = nn.Linear(C, 3 * C), nn.Linear(C, C)


class Block(nn.Module):
    def __init__(self, C, n_heads):
        super().__init__()
        self.ln1, self.ln2 = nn.LayerNorm(C), nn.LayerNorm(C)
        self.attn = CausalSelfAttention(C, n_heads)
        self.mlp = nn.Sequential(nn.Linear(C, 4 * C), nn.GELU(), nn.Linear(4 * C, C))


class GPT(nn.Module):
    def __init__(self, V, block_size=64, C=64, n_heads=4, n_layers=2):
        super().__init__()
        self.tok, self.pos = nn.Embedding(V, C), nn.Embedding(block_size, C)
        self.blocks = nn.ModuleList([Block(C, n_heads) for _ in range(n_layers)])
        self.ln_f = nn.LayerNorm(C)
        self.head = nn.Linear(C, V, bias=False)
        self.head.weight = self.tok.weight                       # weight tying


def n_params(m):
    return sum(p.numel() for p in m.parameters())


m = GPT(50, block_size=16, C=32, n_heads=2, n_layers=2)
print("token embedding", n_params(m.tok))
print("position embedding", n_params(m.pos))
print("attention, one block", n_params(m.blocks[0].attn))
print("mlp, one block", n_params(m.blocks[0].mlp))
print("layer norms, one block", n_params(m.blocks[0].ln1) + n_params(m.blocks[0].ln2))
print("final layer norm", n_params(m.ln_f))
print("head", n_params(m.head))
print("total", n_params(m))
print("12*C^2*L estimate", 12 * 32 * 32 * 2)
```

Reminders: `nn.Linear(a, b)` has `a·b` weights plus `b` biases unless `bias=False`; `nn.LayerNorm(C)` has `C` scales and `C` shifts;
`nn.Embedding(n, C)` has `n·C`; `nn.GELU` has none. `m.parameters()` yields each **tensor object** once, even if two modules share it.

## Example

`n_params(nn.Linear(3, 2))` is `3·2 + 2 = 8`; `n_params(nn.Sequential(nn.Linear(3, 2), nn.ReLU()))` is also 8.

## After you answer

Which line grows when `V` goes from 50 to 50,000? Which lines double when the number of layers doubles?
