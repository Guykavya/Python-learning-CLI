## Hint 1

What does `torch.load(path, weights_only=True)` refuse to load, and what does it accept? Which of `model` and `model.state_dict()`
is "only tensors in plain containers"?

## Hint 2

`save`: `torch.save(model.state_dict(), path)`. `load`: build `MLP(sizes)`, `torch.load(path, weights_only=True)`, then
`load_state_dict` inside `try`; turn the `RuntimeError` it raises on a mismatch into a `ValueError` that names `sizes`.

## Hint 3

```text
save: torch.save(model.state_dict(), path)
load:
    model = MLP(sizes)
    state = torch.load(path, weights_only=True)
    try: model.load_state_dict(state)
    except RuntimeError as e: raise ValueError(f"checkpoint does not match MLP{sizes}: {first line of e}")
    return model.eval()
```
