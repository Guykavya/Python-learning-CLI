## Approach

`nn.Module` registers attributes that are modules or parameters. A Python list is neither, so its layers are invisible to
`parameters()`, `state_dict()`, `.eval()` and `.to()`. Wrapping the list in `nn.Sequential` (or `nn.ModuleList`) registers every layer.
The last Linear outputs logits, so no activation follows it.

## Code

```python
import torch
from torch import nn


class MLP(nn.Module):
    def __init__(self, sizes, dropout=0.0):
        super().__init__()
        layers = []
        for i, (a, b) in enumerate(zip(sizes[:-1], sizes[1:])):
            layers.append(nn.Linear(a, b))
            if i < len(sizes) - 2:
                layers.append(nn.ReLU())
                if dropout > 0:
                    layers.append(nn.Dropout(dropout))
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)
```

## Cost

Parameters: the sum of `a·b + b` over the layers. A forward pass costs O(N · that sum).

## Another way

`self.layers = nn.ModuleList([nn.Linear(a, b) for a, b in ...])` and a `forward` that loops with `F.relu` and `F.dropout(x, p,
self.training)` between layers. That registers the Linears too; the functional dropout needs `self.training` passed by hand, which is
one more thing to forget.
