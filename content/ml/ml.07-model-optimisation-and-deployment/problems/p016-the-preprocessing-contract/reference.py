import torch
from torch import nn


class WithScaling(nn.Module):
    """Raw inputs in, logits out: (x - mean) / std is part of the model, so callers cannot forget it."""

    def __init__(self, inner, mean, std):
        super().__init__()
        self.inner = inner
        self.register_buffer("mean", torch.as_tensor(mean, dtype=torch.float32))
        self.register_buffer("std", torch.as_tensor(std, dtype=torch.float32))

    def forward(self, x):
        return self.inner((x - self.mean) / self.std)
