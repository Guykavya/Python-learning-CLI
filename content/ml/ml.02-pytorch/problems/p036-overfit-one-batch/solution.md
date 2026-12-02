## Approach

Memorising one small batch needs every link of the chain to work: the forward pass must depend on the trainable parameters, the loss
must be the right pairing, gradients must reach every layer, and the update must be applied. A healthy network does it easily; a broken
one stalls at a recognisable level (about 1.6 with the detach here). Training a deep copy keeps the check free of side effects.

## Code

```python
import copy

import torch
from torch import nn


def can_overfit(model, xb, yb, steps=200, lr=1e-2, threshold=0.05):
    m = copy.deepcopy(model)
    m.train()
    opt = torch.optim.Adam(m.parameters(), lr=lr)
    for _ in range(steps):
        opt.zero_grad()
        loss = nn.functional.cross_entropy(m(xb), yb)
        if loss.item() < threshold:
            return True
        loss.backward()
        opt.step()
    return False
```

## Cost

At most `steps` forward and backward passes on one batch, plus one copy of the model: a second or less for small models.

## Another way

Return the final loss instead of a boolean, so the caller sees *how far* from 0 it got (a stall at ln C points at "nothing updates",
a stall at ~1.5 at a capped output). Turn dropout off in the copy (`p = 0`) for this check: dropout makes memorising harder and can
cause a false alarm. With batch norm, use a batch larger than a few examples.
