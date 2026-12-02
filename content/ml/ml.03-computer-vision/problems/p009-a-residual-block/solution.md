## Approach

Build the residual branch `F` as a two-convolution stack. Its first convolution carries the stride, so it decides the output shape. The
shortcut must produce the same shape: the identity when nothing changes, a strided `1x1` convolution with batch norm otherwise. The ReLU
comes **after** the addition, so the block can pass `x` through unchanged (apart from the ReLU) when `F(x) = 0`.

## Code

```python
import torch
import torch.nn.functional as F
from torch import nn

class ResBlock(nn.Module):
    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
            nn.Conv2d(c_out, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out))
        if stride == 1 and c_in == c_out:
            self.shortcut = nn.Identity()
        else:
            self.shortcut = nn.Sequential(nn.Conv2d(c_in, c_out, 1, stride=stride, bias=False), nn.BatchNorm2d(c_out))

    def forward(self, x):
        return F.relu(self.shortcut(x) + self.f(x))
```

Parameter count of `ResBlock(16, 16)`: two convolutions of `16·16·9 = 2,304` weights and two batch norms of 32 parameters: 4,672.
`ResBlock(16, 32, 2)`: `16·32·9 + 64 + 32·32·9 + 64 + 16·32 + 64 = 14,528`.

## Complexity

Two `3x3` convolutions per block: O(N · H_out · W_out · c_out · 9 · (c_in + c_out)) multiplications, plus the cheap `1x1` projection
when the shape changes.

## Another way

The "pre-activation" block (ResNet v2) puts batch norm and ReLU **before** each convolution and adds without a final ReLU:
`x + F(x)` exactly, so the identity path is completely clean. Some implementations also initialise the last batch norm's scale to zero
("zero-init residual"), so every block starts as the identity and very deep networks start training as if they were shallow.
