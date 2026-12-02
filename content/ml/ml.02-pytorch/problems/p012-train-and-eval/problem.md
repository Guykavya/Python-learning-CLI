# train() and eval()

Chapter section 3.2. `model.eval()` and `model.train()` set the `.training` flag of the model **and of every submodule below it**.
Calling them on a submodule changes only that branch. `torch.no_grad()` is separate: it stops graph recording and does not touch
`.training`. Dropout is random only when its `.training` is `True`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch
from torch import nn


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.body = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Dropout(0.5))
        self.head = nn.Sequential(nn.Linear(8, 2), nn.Dropout(0.5))

    def forward(self, x):
        return self.head(self.body(x))


torch.manual_seed(0)
model = Net()
x = torch.randn(8, 4)
print(model.training, model.body[2].training, model.head.training)

model.eval()
print(model.training, model.body[2].training, model.head[1].training)
print(torch.equal(model(x), model(x)))

model.head.train()
print(model.training, model.body[2].training, model.head[1].training)
print(torch.equal(model(x), model(x)))

with torch.no_grad():
    y = model(x)
print(model.head[1].training, y.requires_grad)

model.train()
print(len(list(model.modules())), sum(m.training for m in model.modules()))
```

`model.modules()` yields the model itself and every submodule at every depth. With dropout active, two forward passes of 16 outputs
are (for any practical purpose) never equal.

## Example

For `s = nn.Sequential(nn.Linear(2, 2), nn.Dropout(0.1)); s.eval(); print(s[1].training)` the line is `False`.

## After you answer

A fine-tuning script calls `model.eval()` once before the training loop and `model.head.train()` inside it. Which layers then run in
eval mode during training?
