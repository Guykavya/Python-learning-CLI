## Approach

`to_device` is a recursive walk over the container tree that rebuilds each container with converted children and moves the leaves that
are tensors. Building new containers leaves the input untouched; `tensor.to(device)` already returns a new tensor (or the same one if
it is already there). `pick_device` asks the backends in order of preference each time it is called, so a test (or a machine) can
change the answer.

## Code

```python
import torch


def pick_device():
    if torch.cuda.is_available():
        return "cuda"
    mps = getattr(torch.backends, "mps", None)
    if mps is not None and mps.is_available():
        return "mps"
    return "cpu"


def to_device(obj, device):
    if isinstance(obj, torch.Tensor):
        return obj.to(device)
    if isinstance(obj, dict):
        return {k: to_device(v, device) for k, v in obj.items()}
    if isinstance(obj, list):
        return [to_device(v, device) for v in obj]
    if isinstance(obj, tuple):
        return tuple(to_device(v, device) for v in obj)
    return obj
```

## Cost

O(number of leaves) Python calls, plus the actual copies to the device (the expensive part on a real GPU).

## Another way

`torch.utils._pytree.tree_map(lambda t: t.to(device) if isinstance(t, torch.Tensor) else t, obj)` does the same walk (it is an internal
module, so its name may change). Note the asymmetry the chapter mentions: `tensor.to(device)` returns a **new** tensor that you must
keep, while `model.to(device)` moves the module's parameters **in place** and returns the same module.
