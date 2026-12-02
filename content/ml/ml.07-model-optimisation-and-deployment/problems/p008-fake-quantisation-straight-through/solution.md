## Approach

Fake quantisation computes the values an int8 (or 4-bit) model would use, but keeps them as floats, so autograd still works. Only
`round` is a problem for the gradient, so only `round` is replaced by the STE: forward = the real rounding (the network sees the damage),
backward = identity (the gradient reaches the float weight, which is the one we update). The scale is detached because we treat it as a
constant of the forward pass: the gradient flows through `weight / scale` and `* scale` as plain multiplications.

## Code

```python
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
```

## Complexity

Same cost as a normal `Linear` plus one extra pass over the weights per forward call (`O(out * in)` elementwise operations).

## Another way

`torch.ao.quantization` offers `FakeQuantize` modules that also handle activations and observers. They do the same trick with more
bookkeeping. Another way to write the STE without a `Function`: `w + (torch.round(w) - w).detach()`.
