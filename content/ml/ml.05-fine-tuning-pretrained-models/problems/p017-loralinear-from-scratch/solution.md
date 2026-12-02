## Approach

The update `ΔW = scale · B A` has rank at most `r`. With `B = 0` the layer starts as an exact copy of the pretrained one; training
moves `B` first (the gradient of `A` passes through `B`, so it is zero at the start), then both. Because the update is linear, it can
be added into `W` after training.

## Code

```python
import math

import torch
from torch import nn



class LoRALinear(nn.Module):
    """A frozen Linear plus a trainable low-rank update: base(x) + (alpha / r) * x A^T B^T."""

    def __init__(self, base: nn.Linear, r=8, alpha=16, dropout=0.0):
        super().__init__()
        self.base = base
        for p in self.base.parameters():
            p.requires_grad = False                                         # the pretrained weights stay fixed
        self.r, self.scale = r, alpha / r
        self.A = nn.Parameter(torch.empty(r, base.in_features))
        nn.init.kaiming_uniform_(self.A, a=math.sqrt(5))
        self.B = nn.Parameter(torch.zeros(base.out_features, r))            # zero: delta W starts at 0
        self.drop = nn.Dropout(dropout)

    def forward(self, x):
        return self.base(x) + (self.drop(x) @ self.A.T @ self.B.T) * self.scale

    def merged(self):
        """A plain nn.Linear with weight W + scale * B @ A (same outputs, no extra cost)."""
        lin = nn.Linear(self.base.in_features, self.base.out_features, bias=self.base.bias is not None)
        with torch.no_grad():
            lin.weight.copy_(self.base.weight + self.scale * self.B @ self.A)
            if self.base.bias is not None:
                lin.bias.copy_(self.base.bias)
        return lin
```

## Complexity

Extra parameters `r · (d_in + d_out)` instead of `d_in · d_out` (for 256 × 256 and `r = 8`: 4,096 against 65,536). Extra compute per
input `O(r · (d_in + d_out))`; zero after merging.

## Another way

`peft`'s `LoraLayer` adds the same two matrices as `lora_A` and `lora_B` `nn.Linear` modules without bias, keyed by adapter name so
several adapters can live in one model (problem 19). Some variants initialise `A` with a Gaussian, or scale by `alpha / √r`
(rsLoRA).
