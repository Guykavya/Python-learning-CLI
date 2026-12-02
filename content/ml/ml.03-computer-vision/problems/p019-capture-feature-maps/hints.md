## Hint 1

How do you find the module object for a name? (`dict(model.named_modules())` maps every name to its module.) Where does the hook put the
output so that your function can return it after `model(x)` finishes?

## Hint 2

A hook is a function `hook(module, inputs, output)`; append `output` to a list that your function owns. `register_forward_hook` returns
a handle; `handle.remove()` belongs in a `finally:` block so it runs on success and on error.

## Hint 3

```text
modules = dict(model.named_modules())
if layer_name not in modules: raise KeyError(f"... valid names: {list(modules)}")
captured = []
handle = modules[layer_name].register_forward_hook(lambda m, i, o: captured.append(o.detach()))
try:
    with torch.no_grad(): model(x)
finally:
    handle.remove()
return captured[0]
```
