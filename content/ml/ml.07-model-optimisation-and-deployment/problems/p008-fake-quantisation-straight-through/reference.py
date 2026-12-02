import torch
import torch.nn.functional as F
from torch import nn


class RoundSTE(torch.autograd.Function):
    """round() in the forward pass, identity in the backward pass."""

    @staticmethod
    def forward(ctx, x):
        return torch.round(x)

    @staticmethod
    def backward(ctx, grad_out):
        return grad_out


def fake_quant_weight(weight, bits):
    qmax = 2 ** (bits - 1) - 1
    scale = weight.detach().abs().amax(dim=1, keepdim=True) / qmax          # one scale per output row
    return torch.clamp(RoundSTE.apply(weight / scale), -qmax, qmax) * scale


class QATLinear(nn.Module):
    """A Linear layer whose forward pass sees the fake-quantised weight; the stored weight stays float32."""

    def __init__(self, linear, bits):
        super().__init__()
        self.linear, self.bits = linear, bits

    def forward(self, x):
        return F.linear(x, fake_quant_weight(self.linear.weight, self.bits), self.linear.bias)
