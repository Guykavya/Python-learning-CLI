# Capture feature maps

Chapter sections 3.3 and 7.1. To look inside a network you need the output of one inner layer, its **feature maps**. A forward hook
receives `(module, inputs, output)` every time the module runs; register one, run the model, keep the output, remove the hook.

Write `feature_maps(model, x, layer_name)` in `solution.py`:

- `layer_name` is a name as listed by `model.named_modules()` (for example `"features.0"` or `"head.2"`).
- Register a forward hook on that module, run `model(x)` under `torch.no_grad()`, and return the module's output (a tensor with no
  gradient history).
- **Always** remove the hook afterwards, even if the forward pass raises (`try` / `finally`): a forgotten hook keeps firing, and keeps
  tensors alive, on every later call.
- An unknown name raises `KeyError` whose message lists the valid names, so the user can see the typo.
- Do not change the model's train/eval mode.

Use only torch (no scikit-learn, SciPy or pandas, M1).

## Example

```python
net = nn.Sequential(nn.Conv2d(1, 4, 3, padding=1), nn.ReLU(), nn.MaxPool2d(2), nn.Flatten(), nn.Linear(4 * 4 * 4, 10))
feature_maps(net, torch.randn(2, 1, 8, 8), "0").shape        # torch.Size([2, 4, 8, 8])
feature_maps(net, torch.randn(2, 1, 8, 8), "2").shape        # torch.Size([2, 4, 4, 4])
feature_maps(net, torch.randn(2, 1, 8, 8), "conv1")
# KeyError: "no layer named 'conv1'; valid names: '', '0', '1', '2', '3', '4'"
```

The exact wording of the message is up to you, but it must contain the valid names.
