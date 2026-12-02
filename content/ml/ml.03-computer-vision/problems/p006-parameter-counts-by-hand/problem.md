# Parameter counts by hand

Chapter sections 2.1 and 2.5. A `Conv2d(C_in, C_out, k)` holds `C_out` filters of shape `(C_in, k, k)` plus one bias per output
channel. With `groups=g` each filter only sees `C_in / g` input channels; a **depthwise** convolution has `groups = C_in`.

Hand-trace the program and write **every line it prints**, in order, in `answer.txt`. Do not run it first.

```python
from torch import nn


def count(*layers):
    return sum(p.numel() for m in layers for p in m.parameters())


print("3x3 conv, 3 -> 16:", count(nn.Conv2d(3, 16, 3)))
print("1x1 conv, 16 -> 32:", count(nn.Conv2d(16, 32, 1)))
print("depthwise 3x3, 32 channels:", count(nn.Conv2d(32, 32, 3, groups=32)))
print("3x3 conv, 32 -> 64, no bias:", count(nn.Conv2d(32, 64, 3, bias=False)))
print("separable 32 -> 64:", count(nn.Conv2d(32, 32, 3, groups=32, bias=False), nn.Conv2d(32, 64, 1)))
print("BatchNorm2d(64):", count(nn.BatchNorm2d(64)))
```

## Example

`count(nn.Conv2d(3, 8, 3, padding=1))` is `8 x (3 x 3 x 3) + 8 = 224`. Padding and stride change the output size, never the number of
parameters.

## After you answer

How many times fewer parameters does the separable pair have than a regular `nn.Conv2d(32, 64, 3)`?
