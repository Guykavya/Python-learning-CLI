## Approach

Look the module up by name, attach a hook that stores its output, run one forward pass, and detach the hook in `finally`. The hook sees
the output of exactly that module, whatever the model's `forward` does around it, which is why hooks work on any architecture without
changing its code.

## Code

```python
import torch


def feature_maps(model, x, layer_name):
    modules = dict(model.named_modules())
    if layer_name not in modules:
        valid = ", ".join(repr(n) for n in modules)
        raise KeyError(f"no layer named {layer_name!r}; valid names: {valid}")
    captured = []
    handle = modules[layer_name].register_forward_hook(lambda m, inputs, out: captured.append(out.detach()))
    try:
        with torch.no_grad():
            model(x)
    finally:
        handle.remove()
    return captured[0]
```

## Complexity

One forward pass; the hook adds nothing but a reference to one tensor.

## Another way

For a `Sequential`, `model[:k+1](x)` runs the first layers only, cheaper but not general. `torchvision.models.feature_extraction`
(`create_feature_extractor`) rewrites the model's graph to return any named intermediate outputs, and is the tool for big models. If the
same module runs twice in one forward pass (a shared layer), the hook fires twice: return the list, or decide which call you want.
