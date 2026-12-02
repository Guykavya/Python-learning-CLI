import torch
import torch.nn.functional as F
from torch import nn


class RoundSTE(torch.autograd.Function):
    """round() in the forward pass, identity in the backward pass."""

    @staticmethod
    def forward(ctx, x):
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad_out):
        raise NotImplementedError


def fake_quant_weight(weight, bits):
    """Per-row symmetric fake quantisation: round to the int grid, then multiply by the scale again (still float)."""
    raise NotImplementedError


class QATLinear(nn.Module):
    """A Linear layer whose forward pass sees the fake-quantised weight; the stored weight stays float32."""

    def __init__(self, linear, bits):
        super().__init__()
        self.linear, self.bits = linear, bits

    def forward(self, x):
        raise NotImplementedError
