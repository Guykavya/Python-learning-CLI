# Learning rate per step

Chapter sections 5.1 and 5.2. `StepLR(optimizer, step_size, gamma)` multiplies the learning rate of **every parameter group** by
`gamma` after every `step_size` calls of `scheduler.step()`. The current rate lives in `optimizer.param_groups[i]["lr"]`. The right
order in a loop is `optimizer.step()` and then `scheduler.step()`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch
from torch import nn

p = nn.Parameter(torch.zeros(1))
q = nn.Parameter(torch.zeros(1))
opt = torch.optim.SGD([{"params": [p], "lr": 0.8}, {"params": [q], "lr": 0.1}])
sched = torch.optim.lr_scheduler.StepLR(opt, step_size=2, gamma=0.5)

for epoch in range(6):
    lrs = [g["lr"] for g in opt.param_groups]
    print(f"epoch {epoch}: {lrs[0]:.4f} {lrs[1]:.4f}")
    opt.step()
    sched.step()

print(f"after: {sched.get_last_lr()[0]:.4f} {sched.get_last_lr()[1]:.4f}")
```

(`p` and `q` have no gradients, so `opt.step()` changes nothing here; it is there to keep the order of calls right.)

## Example

With one group at `lr = 1.0`, `StepLR(step_size=3, gamma=0.1)` and the same loop, epochs 0, 1, 2 print `1.0000` and epoch 3 prints
`0.1000`.

## After you answer

Write `lr(epoch)` as a formula for `StepLR`. Which epoch is the first to use a quarter of the starting rate?
