# Save the state, not the object

Chapter sections 7.1 and 7.3. Save a model's **`state_dict`** (a dict of tensors), not the model object: a pickled object is tied to
the exact class and file layout, and loading pickles can run code. To load, rebuild the model from code and call `load_state_dict`,
with `torch.load(path, weights_only=True)`.

Put this `MLP` (from section 3.1) in your `solution.py`, then write two functions:

```python
class MLP(nn.Module):
    def __init__(self, sizes):
        super().__init__()
        layers = []
        for i, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
            layers.append(nn.Linear(a, b))
            if i < len(sizes) - 2:
                layers.append(nn.ReLU())
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)
```

1. `save(model, path)`: write `model.state_dict()` to `path` with `torch.save`. Nothing else in the file.
2. `load(path, sizes)`: build `MLP(sizes)`, load the weights with `torch.load(path, weights_only=True)`, put the model in **eval** mode
   and return it. If the file does not fit the architecture, raise `ValueError` with a message that contains the `sizes` you tried
   (for example `"checkpoint does not match MLP[64, 16, 10]: ..."`).

## Example

```python
m = MLP([64, 32, 10]); save(m, tmp / "mlp.pt")
m2 = load(tmp / "mlp.pt", [64, 32, 10])
torch.equal(m.eval()(x), m2(x))              # True
load(tmp / "mlp.pt", [64, 16, 10])           # ValueError: checkpoint does not match MLP[64, 16, 10]: ...
```
