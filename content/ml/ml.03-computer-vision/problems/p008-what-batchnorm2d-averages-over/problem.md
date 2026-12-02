# What BatchNorm2d averages over

Chapter section 3.2. `BatchNorm2d(C)` computes, for each channel, one mean and one variance over the **batch and both spatial
dimensions**, `(N, H, W)`. In train mode it normalises with those batch statistics (using the population variance) and moves its
running statistics 10% of the way towards them (`momentum = 0.1`); the running variance is updated with the **unbiased** variance
(divided by `n - 1`). In eval mode it uses the running statistics. At creation `running_mean = 0`, `running_var = 1`, scale 1,
shift 0, `eps = 1e-5`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first. Every number is printed
with two decimals.

```python
import torch
from torch import nn

x = torch.tensor([[[[1., 2.], [3., 4.]], [[0., 0.], [2., 2.]]],
                  [[[5., 6.], [7., 8.]], [[4., 4.], [6., 6.]]]])        # shape (N, C, H, W) = (2, 2, 2, 2)
print(x.mean(dim=(2, 3)).tolist())
m = x.mean(dim=(0, 2, 3))
v = x.var(dim=(0, 2, 3), correction=0)
for c in range(2):
    print(f"channel {c}: mean {m[c].item():.2f} var {v[c].item():.2f}")
bn = nn.BatchNorm2d(2)
y = bn(x)
print(f"{y[0, 0, 0, 0].item():.2f} {y[1, 1, 1, 1].item():.2f}")
print(f"{bn.running_mean[0].item():.2f} {bn.running_mean[1].item():.2f}")
print(f"{bn.running_var[0].item():.2f} {bn.running_var[1].item():.2f}")
bn.eval()
print(f"{bn(x)[0, 0, 0, 0].item():.2f}")
```

## Example

For a single channel holding `2, 4, 6, 8` (in any arrangement over N, H, W): mean 5, population variance `(9 + 1 + 1 + 9) / 4 = 5`,
unbiased variance `20 / 3 = 6.67`. After one train-mode call, `running_mean = 0.9 · 0 + 0.1 · 5 = 0.50`.

## After you answer

Why is the first printed line **not** what batch norm uses? With a batch of one image, which of the printed numbers would change?
