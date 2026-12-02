## Approach

Two convolution stages extract local patterns and shrink the image (8 → 4 → 2) while increasing the channels (1 → 16 → 32); batch norm
keeps the activations well scaled, which makes Adam's job easy. The head flattens the `32 × 2 × 2 = 128` features into one Linear layer.
Most parameters sit in the second convolution (`32 · 16 · 9 + 32 = 4,640`); the head adds only 1,290.

## Code

```python
import torch
from torch import nn


class SmallCNN(nn.Module):
    def __init__(self, channels=(16, 32), n_classes=10, dropout=0.0):
        super().__init__()
        c1, c2 = channels
        self.features = nn.Sequential(
            nn.Conv2d(1, c1, 3, padding=1), nn.BatchNorm2d(c1), nn.ReLU(), nn.MaxPool2d(2),     # 8x8 -> 4x4
            nn.Conv2d(c1, c2, 3, padding=1), nn.BatchNorm2d(c2), nn.ReLU(), nn.MaxPool2d(2))    # 4x4 -> 2x2
        self.head = nn.Sequential(nn.Flatten(), nn.Dropout(dropout), nn.Linear(c2 * 2 * 2, n_classes))

    def forward(self, x):
        return self.head(self.features(x))
```

## Cost

Parameters: `(9·c1 + c1) + 2·c1 + (9·c1·c2 + c2) + 2·c2 + (4·c2·n + n)` = 6,186 for the defaults. A forward pass costs about
`N · (64 · 9 · c1 + 16 · 9 · c1 · c2)` multiplications, a few hundred thousand per image.

## Another way

`nn.AdaptiveAvgPool2d(1)` before the flatten makes the head independent of the image size (`Linear(c2, n_classes)`), the usual choice in
modern CNNs (ml.03). Without batch norm the network still learns here, a little more slowly; set `bias=False` on a conv that is
followed by batch norm, because the norm's shift makes the bias redundant.
