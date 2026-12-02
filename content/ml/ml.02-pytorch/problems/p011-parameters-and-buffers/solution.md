## Approach

`register_buffer` puts the tensor in `state_dict` and lets `.to()`, `.double()` and `.cuda()` convert it, while keeping it out of
`parameters()` (so no optimiser touches it). `self.training` is set by `.train()` / `.eval()`. The update is bookkeeping, so it runs
under `torch.no_grad()` and in place; the returned `x - mean` still depends on `x`, so gradients reach the input.

## Code

```python
import torch
from torch import nn


class RunningMean(nn.Module):
    def __init__(self, dim, momentum=0.1):
        super().__init__()
        self.momentum = momentum
        self.register_buffer("mean", torch.zeros(dim))

    def forward(self, x):
        if self.training:
            with torch.no_grad():
                self.mean.mul_(1 - self.momentum).add_(x.mean(0), alpha=self.momentum)
        return x - self.mean
```

## Cost

O(N · dim) per forward; the buffer is `dim` numbers.

## Another way

`self.mean = (1 - m) * self.mean + m * x.mean(0).detach()` also works: assigning a tensor to the name of a registered buffer keeps it a
buffer. It allocates a new tensor each step, which is fine here. `nn.BatchNorm1d(dim, affine=False)` keeps the same kind of running
mean (plus a variance) with exactly this momentum convention.
