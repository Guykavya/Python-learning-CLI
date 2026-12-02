# Shapes through a CNN

Chapter section 9.1. Image tensors are `(N, C, H, W)`. A convolution with kernel `k`, padding `p` and stride `s` turns a side of `H`
pixels into `floor((H + 2p - k) / s) + 1`; its output has as many channels as it has filters. `MaxPool2d(2)` halves each side (rounding
down). A `Conv2d(c_in, c_out, k)` has `c_out · c_in · k · k` weights plus `c_out` biases.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
import torch
from torch import nn

x = torch.zeros(5, 1, 8, 8)
conv1 = nn.Conv2d(1, 8, kernel_size=3, padding=1)
pool = nn.MaxPool2d(2)
conv2 = nn.Conv2d(8, 16, kernel_size=3)

h = conv1(x)
print(tuple(h.shape))
h = pool(h)
print(tuple(h.shape))
h = conv2(h)
print(tuple(h.shape))
h = pool(h)
print(tuple(h.shape))
h = h.flatten(1)
print(tuple(h.shape))

print(sum(p.numel() for p in conv1.parameters()), sum(p.numel() for p in conv2.parameters()))
print(tuple(nn.Conv2d(1, 4, kernel_size=3, stride=2, padding=1)(x).shape))
```

Note that `conv2` has **no** padding.

## Example

`nn.Conv2d(1, 2, kernel_size=5)(torch.zeros(3, 1, 8, 8)).shape` is `(3, 2, 4, 4)`: `8 + 0 - 5 + 1 = 4`.

## After you answer

Which `nn.Linear` would you put after the flatten for 10 classes? What would change in it if `conv2` had `padding=1`?
