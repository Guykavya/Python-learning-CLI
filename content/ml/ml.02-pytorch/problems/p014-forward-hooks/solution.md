## Approach

A **hook factory** `make_hook(name)` gives each hook its own name through a closure. `named_modules()` supplies the dotted names. The
handles go in a list, and `try`/`finally` guarantees that they are removed even when the model raises; the exception still reaches
the caller. `no_grad` keeps the inspection from building a graph.

## Code

```python
import torch
from torch import nn


def activation_stats(model, x, layer_type=nn.ReLU):
    stats = {}

    def make_hook(name):
        def hook(module, inputs, out):
            stats[name] = (out.mean().item(), out.std().item())
        return hook

    handles = [m.register_forward_hook(make_hook(name))
               for name, m in model.named_modules() if isinstance(m, layer_type)]
    try:
        with torch.no_grad():
            model(x)
    finally:
        for h in handles:
            h.remove()
    return stats
```

## Cost

One forward pass plus O(size of each hooked output) for the statistics.

## Another way

`functools.partial(hook, name=name)` instead of the factory. Or a `contextlib.ExitStack`: `stack.callback(h.remove)` for each handle
inside a `with ExitStack() as stack:` block. A lambda in a loop (`lambda m, i, o: stats.__setitem__(name, ...)`) is the classic trap:
every lambda sees the **last** `name` of the loop.
