# Device-agnostic helpers

Chapter section 8.1. Training code should never hard-code `"cuda"`: choose the device once and move the model and every batch to it.
Batches are often nested (a dict of tensors, a tuple of a tensor and a list of lengths), so a helper that moves "everything that is a
tensor" saves many lines.

Write two functions:

1. `pick_device()`: return the string `"cuda"` if `torch.cuda.is_available()`, otherwise `"mps"` if
   `torch.backends.mps.is_available()`, otherwise `"cpu"`. (Call the functions every time; do not decide at import.)
2. `to_device(obj, device)`: return a copy of `obj` with every tensor moved by `.to(device)`, at any depth inside `dict`, `list` and
   `tuple`. Keep the container types (a tuple stays a tuple, a dict keeps its keys); return anything that is not a tensor or one of
   those containers **unchanged** (the same object). Do not change `obj` itself.

## Example

```python
batch = {"x": torch.ones(2, 3), "meta": {"lengths": [torch.tensor([3, 1])], "name": "train"}, "pair": (torch.zeros(1), 5)}
out = to_device(batch, "meta")      # the "meta" device: tensors with a shape but no data; it exists on every machine
out["x"].device.type                # 'meta'
out["meta"]["lengths"][0].device.type, out["meta"]["name"]    # ('meta', 'train')
type(out["pair"]), out["pair"][1]   # (<class 'tuple'>, 5)
batch["x"].device.type              # 'cpu'   (the input is unchanged)
```

The tests use the `"meta"` device to check that tensors really moved (there is no GPU on the test machine), and they replace
`torch.cuda.is_available` with a fake to check `pick_device`.
