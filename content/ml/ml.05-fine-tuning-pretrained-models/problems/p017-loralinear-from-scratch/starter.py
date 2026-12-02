import math

import torch
from torch import nn


class LoRALinear(nn.Module):
    """A frozen Linear plus a trainable low-rank update: base(x) + (alpha / r) * x A^T B^T."""

    def __init__(self, base: nn.Linear, r=8, alpha=16, dropout=0.0):
        super().__init__()
        self.base = base
        raise NotImplementedError("freeze base, create A (kaiming) and B (zeros), scale = alpha / r")

    def forward(self, x):
        return self.base(x)

    def merged(self):
        """A plain nn.Linear with weight W + scale * B @ A (same outputs, no extra cost)."""
        raise NotImplementedError("merged")
