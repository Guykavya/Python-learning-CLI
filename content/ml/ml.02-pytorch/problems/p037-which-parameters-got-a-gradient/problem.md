# Which parameters got a gradient?

Chapter sections 2.3, 3.6 and 10.3. After a `backward()`, a parameter's `.grad` is filled only if the graph from the loss **reaches** it
and it has `requires_grad=True`. `.detach()` cuts the graph at that point; a parameter with `requires_grad_(False)` is skipped; a
branch that bypasses the cut (a skip connection) still carries gradients to its own parameters.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch
from torch import nn


class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.l1 = nn.Linear(4, 8)
        self.l2 = nn.Linear(8, 8)
        self.l3 = nn.Linear(8, 3)
        self.skip = nn.Linear(4, 3)

    def forward(self, x):
        h = torch.relu(self.l1(x))
        h = torch.relu(self.l2(h)).detach()
        return self.l3(h) + self.skip(x)


torch.manual_seed(0)
net = Net()
net.l3.bias.requires_grad_(False)
loss = net(torch.randn(5, 4)).pow(2).mean()
loss.backward()

for name, p in net.named_parameters():
    print(name, p.requires_grad, p.grad is None)
print(sum(p.numel() for p in net.parameters() if p.grad is not None))

net.zero_grad()
print(all(p.grad is None for p in net.parameters()))
```

`named_parameters()` lists the parameters in the order the layers were assigned in `__init__`, weight before bias. `nn.Linear(a, b)`
has a `(b, a)` weight and a `(b,)` bias. `zero_grad()` sets gradients to `None` by default.

## Example

For `lin = nn.Linear(2, 1); lin(torch.ones(1, 2).detach()).sum().backward(); print(lin.weight.grad is None)` the line is `False`:
detaching the **input** does not cut the layer's own parameters off from the loss.

## After you answer

Which layers would learn if this model were trained? Which line of `diagnose` (section 10.3) reveals the bug?
