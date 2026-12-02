## Approach

The global norm treats all gradients as one long vector. If it exceeds `max_norm`, every gradient is multiplied by
`max_norm / total`, which keeps the direction and caps the length. `clip_grad_norm_` does this in place and returns the norm it
measured **before** clipping. The step must come after, so it uses the clipped gradients.

## Code

```python
import torch
from torch import nn


def clip_and_step(model, opt, max_norm):
    total = nn.utils.clip_grad_norm_(model.parameters(), max_norm)
    opt.step()
    return float(total)
```

## Cost

One pass over all gradients to compute the norm and one to rescale: O(number of parameters).

## Another way

By hand: `total = torch.sqrt(sum((p.grad ** 2).sum() for p in params))`; `scale = min(1, max_norm / (total + 1e-6))`; multiply each
`p.grad` by `scale` under `no_grad`. `clip_grad_value_` clips each element to `[-v, v]` instead, which changes the direction and is
rarely what you want. Logging the returned norm every step is a cheap early warning: spikes come before `nan`s.
