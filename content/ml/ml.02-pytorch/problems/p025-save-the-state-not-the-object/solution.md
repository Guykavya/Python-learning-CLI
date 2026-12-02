## Approach

A `state_dict` is just named tensors, so the file is portable and safe to load with `weights_only=True`. The architecture lives in
code (the `MLP` class plus `sizes`); loading rebuilds it and fills in the tensors. `load_state_dict` is strict: a missing key, an extra
key or a shape mismatch raises `RuntimeError`, which `load` re-raises as a `ValueError` with the architecture in the message, so the
caller sees immediately which config is wrong.

## Code

```python
def save(model, path):
    torch.save(model.state_dict(), path)


def load(path, sizes):
    model = MLP(sizes)
    state = torch.load(path, weights_only=True)
    try:
        model.load_state_dict(state)
    except RuntimeError as e:
        first = str(e).splitlines()[0]
        raise ValueError(f"checkpoint does not match MLP{list(sizes)}: {first}") from e
    return model.eval()
```

## Cost

File size = 4 bytes per float32 parameter plus a small header. Loading reads it once.

## Another way

Save the architecture **with** the weights: `torch.save({"sizes": sizes, "state": model.state_dict()}, path)`, so `load(path)` needs no
`sizes` argument (plain lists and ints are allowed under `weights_only=True`). That is what p039's artefact does. For GPU checkpoints
loaded on a CPU, add `map_location="cpu"`.
