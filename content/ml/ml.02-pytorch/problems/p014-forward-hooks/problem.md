# Forward hooks

Chapter section 3.5. `layer.register_forward_hook(fn)` makes PyTorch call `fn(module, inputs, output)` every time `layer` runs, and
returns a **handle**; `handle.remove()` takes the hook away again. Hooks let you look inside a model without changing its code, and
a hook you forget to remove keeps running (and keeps references alive) for the rest of the program.

Write `activation_stats(model, x, layer_type=nn.ReLU)`:

- Register a forward hook on every submodule `m` of `model` with `isinstance(m, layer_type)`, keyed by its name from
  `model.named_modules()` (for example `"1"` or `"body.1"`).
- Run `model(x)` once, without recording a graph (`torch.no_grad()`).
- Return a dict `{name: (mean, std)}` with the mean and standard deviation of that layer's **output**, as Python floats computed with
  `out.mean().item()` and `out.std().item()`.
- Remove **every** hook before returning, **even if the forward pass raises** (then let the exception propagate).

## Example

```python
torch.manual_seed(0)
model = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 8), nn.ReLU(), nn.Linear(8, 2))
stats = activation_stats(model, torch.randn(32, 4))
sorted(stats)                          # ['1', '3']
mean, std = stats["1"]                 # floats; mean >= 0 because ReLU outputs are never negative
model[1]._forward_hooks                # OrderedDict()  -- empty again
```
