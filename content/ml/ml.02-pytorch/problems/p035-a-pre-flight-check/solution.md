## Approach

Order matters. Data checks first, because they are cheap and because a bad label would crash the loss. Then one forward pass in train
mode gives the initial loss, which should be close to `ln C` for a freshly initialised classifier (every class about equally likely);
far from it means the output layer or the inputs are badly scaled. One backward pass then shows which trainable parameters the graph
never reaches. No optimiser is involved, so the weights do not change; clearing the gradients leaves the model as it came.

## Code

```python
import math

import torch
from torch import nn


def preflight(model, loader, n_classes):
    flags = []
    xb, yb = next(iter(loader))
    labels_ok = (not yb.is_floating_point()) and int(yb.min()) >= 0 and int(yb.max()) < n_classes
    if not labels_ok:
        flags.append("label_range")
    if len(yb) > 1 and len(torch.unique(yb)) == 1:
        flags.append("single_class")
    x = xb.float()
    if abs(x.mean().item()) > 5 or x.std().item() > 5:
        flags.append("unnormalised")
    if labels_ok:
        model.train()
        model.zero_grad()
        loss = nn.functional.cross_entropy(model(xb), yb.long())
        if abs(loss.item() - math.log(n_classes)) > 1.0:
            flags.append("initial_loss")
        loss.backward()
        if any(p.requires_grad and p.grad is None for p in model.parameters()):
            flags.append("no_grad")
        model.zero_grad()
    return flags
```

## Cost

One batch: one forward and one backward pass. Seconds at most, against hours for a failed run.

## Another way

Add the strongest check of section 10.4, "overfit one batch" (p036), on a **copy** of the model so the original is untouched; it catches
bugs the flags miss (a wrong loss pairing, a broken update). The thresholds (5, 1.0) are rules of thumb: tune them to your data, and log
the raw numbers next to the flags so a human can judge borderline cases.
