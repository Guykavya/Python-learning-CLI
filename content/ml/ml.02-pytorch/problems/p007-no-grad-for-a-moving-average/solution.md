## Approach

The update must change the **existing** parameter tensors (so the module, its optimiser and its `state_dict` still refer to them) and
must not be recorded (it is not part of any loss). In-place methods do the first, `torch.no_grad()` the second. Reading `o` never
touches the online model's `.grad`.

## Code

```python
import torch


def ema_update(target, online, tau):
    with torch.no_grad():
        for t, o in zip(target.parameters(), online.parameters()):
            t.mul_(tau).add_(o, alpha=1 - tau)
```

## Cost

One pass over the parameters: O(number of parameters), no extra memory.

## Another way

`torch._foreach_mul_` / `torch._foreach_add_` update a whole list at once and are what fast EMA implementations use. Or
`t.lerp_(o, 1 - tau)`, which computes `t + (1 - tau)(o - t)`, the same formula. Buffers (batch-norm statistics) usually get copied or
averaged too; loop over `target.buffers()` the same way if the model has them.
