import torch
from torch import nn


class WithScaling(nn.Module):
    """Raw inputs in, logits out: (x - mean) / std is part of the model, so callers cannot forget it.

    Store `mean` and `std` as BUFFERS (register_buffer) named "mean" and "std", float32.
    """

    def __init__(self, inner, mean, std):
        super().__init__()
        self.inner = inner

    def forward(self, x):
        raise NotImplementedError
