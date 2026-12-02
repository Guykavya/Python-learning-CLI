## Approach

The stem lifts the one-channel image to `w1` maps. One residual block at full resolution refines them; the down-sampling block halves the
size (8 → 4) and doubles the channels, with a `1x1` projection on its shortcut. Global average pooling turns each of the `w2` maps into
one number, so the head is a tiny `Linear(w2, n_classes)` and the network works for any input size.

## Code

```python
import torch
import torch.nn.functional as F
from torch import nn

class ResBlock(nn.Module):
    def __init__(self, c_in, c_out, stride=1):
        super().__init__()
        self.f = nn.Sequential(
            nn.Conv2d(c_in, c_out, 3, stride=stride, padding=1, bias=False), nn.BatchNorm2d(c_out), nn.ReLU(),
            nn.Conv2d(c_out, c_out, 3, padding=1, bias=False), nn.BatchNorm2d(c_out))
        if stride == 1 and c_in == c_out:
            self.shortcut = nn.Identity()
        else:
            self.shortcut = nn.Sequential(nn.Conv2d(c_in, c_out, 1, stride=stride, bias=False), nn.BatchNorm2d(c_out))

    def forward(self, x):
        return F.relu(self.shortcut(x) + self.f(x))


class TinyResNet(nn.Module):
    def __init__(self, n_classes=10, widths=(16, 32), blocks_per_stage=1):
        super().__init__()
        w1, w2 = widths
        layers = [nn.Conv2d(1, w1, 3, padding=1, bias=False), nn.BatchNorm2d(w1), nn.ReLU()]
        layers += [ResBlock(w1, w1) for _ in range(blocks_per_stage)]
        layers += [ResBlock(w1, w2, stride=2)] + [ResBlock(w2, w2) for _ in range(blocks_per_stage - 1)]
        self.features = nn.Sequential(*layers)
        self.head = nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Flatten(), nn.Linear(w2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))
```

## Complexity

19,706 parameters; the down-sampling block holds three quarters of them. A forward pass costs about 1.5 million multiply-adds per 8x8
image, most of it in the two convolutions at width 16 on the full 8x8 grid.

## Another way

To fit `blocks_per_stage=2` in the same budget, narrow the network (`widths=(12, 24)`) or replace some `3x3` convolutions by
depthwise-separable pairs (section 2.5). Budgets matter on small devices; on 8x8 digits a plain `SmallCNN` with 5,178 parameters is
already about as accurate, which is the honest conclusion of section 4: residual connections pay off when the network is **deep**.
