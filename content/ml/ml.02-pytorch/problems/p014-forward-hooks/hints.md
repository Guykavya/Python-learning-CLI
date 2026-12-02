## Hint 1

The hook needs to know which **name** to store its numbers under, but PyTorch calls it as `hook(module, inputs, output)`. How can each
hook carry its own name? (A function that builds and returns the hook, as in section 3.5.)

## Hint 2

Keep the handles in a list. Put the forward pass in `try:` and the `handle.remove()` loop in `finally:`, so it runs whether the
forward pass succeeds or raises.

## Hint 3

```text
stats = {}
def make_hook(name): return a hook that stores stats[name] = (out.mean().item(), out.std().item())
handles = [m.register_forward_hook(make_hook(name)) for name, m in model.named_modules() if isinstance(m, layer_type)]
try:
    with no_grad: model(x)
finally:
    for h in handles: h.remove()
return stats
```
