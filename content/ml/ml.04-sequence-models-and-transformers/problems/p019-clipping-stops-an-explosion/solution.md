## Approach

A ReLU RNN with a recurrent matrix of spectral radius well above 1 multiplies the signal at every step, forwards and backwards. The
first gradient is astronomically large, plain SGD takes an astronomically large step, the next forward pass overflows, and the loss
becomes `inf`/`nan`. Clipping caps the size of each update at `lr · clip` (for SGD) while keeping its direction, so training proceeds
and the loss falls.

## Code

```python

import torch
import torch.nn.functional as F


def train_steps(model, x, y, steps=50, lr=0.1, clip=None):
    """Full-batch SGD on (x, y). Returns the list of the `steps` losses (Python floats), recorded before each update."""
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    losses = []
    for _ in range(steps):
        logits = model(x)                                            # (B, T, V)
        loss = F.cross_entropy(logits.reshape(-1, logits.shape[-1]), y.reshape(-1))
        opt.zero_grad()
        loss.backward()
        if clip is not None:
            torch.nn.utils.clip_grad_norm_(model.parameters(), clip)  # rescale the global norm to at most `clip`
        opt.step()
        losses.append(loss.item())
    return losses
```

## Complexity

The same as an unclipped step plus one pass over the gradients to compute the global norm: negligible.

## Another way

`torch.nn.utils.clip_grad_value_` clips every component separately to `[-c, c]`, which changes the direction of the update; norm
clipping is the usual choice. The chapter's `train_lm` clips at 1.0 on every model as a habit: it costs nothing when gradients are
normal and saves a run when one batch produces a spike. With Adam the explosion is milder (Adam normalises step sizes), but a single
huge gradient still corrupts its running averages.
