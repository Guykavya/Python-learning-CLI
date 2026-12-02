# A shape table

Chapter section 3.3. When a CNN fails with `mat1 and mat2 shapes cannot be multiplied`, a table of every layer's output shape finds the
mistake in seconds. The chapter's `shape_table` registers a forward hook on every **leaf** module, runs one batch, and records what
each layer produced. Here it returns a list of rows instead of a pandas table.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch
from torch import nn


def shape_table(model, x):
    rows, hooks = [], []
    for name, mod in model.named_modules():
        if not list(mod.children()):                                  # leaf layers only
            hooks.append(mod.register_forward_hook(
                lambda m, i, o, name=name: rows.append((name, type(m).__name__, tuple(o.shape)))))
    was_training = model.training
    model.eval()
    with torch.no_grad():
        model(x)
    model.train(was_training)
    for h in hooks:
        h.remove()
    return rows


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.features = nn.Sequential(
            nn.Conv2d(1, 6, 3), nn.BatchNorm2d(6), nn.ReLU(), nn.MaxPool2d(2),
            nn.Conv2d(6, 12, 3, padding=1, stride=2))
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(12, 5))

    def forward(self, x):
        return self.head(self.features(x))


net = Net()
for name, kind, shape in shape_table(net, torch.randn(2, 1, 8, 8)):
    print(name, kind, shape)
print(sum(p.numel() for p in net.parameters()))
```

`named_modules()` walks the model depth-first in the order the attributes were assigned; the model itself and the two `Sequential`
containers have children, so they get no row. A one-element tuple prints as `(12,)`; a longer one as `(2, 12)`.

## Example

For `nn.Sequential(nn.Conv2d(3, 4, 5), nn.Flatten())` and an input `(1, 3, 6, 6)` the table would print `0 Conv2d (1, 4, 2, 2)` and
`1 Flatten (1, 16)`: a sequential's children are named `0`, `1`, ...

## After you answer

Replace `AdaptiveAvgPool2d(1)` by nothing (keep `Flatten` and the `Linear`). Which line raises, and with which shapes?
