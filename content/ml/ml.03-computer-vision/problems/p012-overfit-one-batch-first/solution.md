## Approach

The function is the smallest possible training loop: one fixed batch, `steps` updates, and the last loss as a number. Its value is
diagnostic: a healthy network with enough capacity memorises 32 examples (loss → 0); a network that cannot do even that has a bug or a
structural bottleneck.

## Code

```python
import torch
import torch.nn.functional as F


def overfit_check(model, xb, yb, steps=100, lr=1e-2):
    model.train()
    opt = torch.optim.Adam([p for p in model.parameters() if p.requires_grad], lr=lr)
    loss = None
    for _ in range(steps):
        loss = F.cross_entropy(model(xb), yb)
        opt.zero_grad()
        loss.backward()
        opt.step()
    return loss.item()
```

## Complexity

`steps` forward and backward passes on one batch: about half a second for the chapter's CNN and 100 steps.

## Another way

Also return the whole list of losses and look at its shape: a loss that never moves points at frozen or disconnected parameters
(compare with ml.02's `diagnose`), a loss that falls to a plateau far above 0 at a bottleneck or wrong labels, a loss that explodes at
the learning rate.
