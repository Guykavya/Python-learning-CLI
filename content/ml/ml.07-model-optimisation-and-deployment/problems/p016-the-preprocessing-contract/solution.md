## Approach

The contract between a model and its callers should be as small as possible. If the model expects `(x - mean) / std` and the caller
must do it, every client (a web service, a phone app, a notebook) is a place to forget it. Moving the two operations inside the module
puts them in the graph (`Sub`, `Div`) and in the saved file; the callers send **raw** values. Buffers are the right container: constants
that are saved and exported but never updated by the optimiser.

## Code

```python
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
```

## Complexity

Two elementwise operations per input; negligible next to the first layer.

## Another way

Keep preprocessing outside the graph when it is not deterministic arithmetic (tokenisation, image decoding, resizing); then protect it
with a **golden test**: a handful of raw inputs and the answers the offline pipeline produced, checked in CI against the deployed
artifact. The golden test also catches mistakes a range check cannot (an inverted image, transposed pixels). Best: do both.
