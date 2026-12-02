## Approach

Fix the three properties of section 1.1 one at a time. **dtype:** `torch.tensor(X, dtype=torch.float32)` copies the array and
converts it, so later writes never reach `X`. **Range:** divide by 16, the largest pixel value of this dataset. **Shape:** `reshape`
to `(N, 1, 8, 8)`; the 64 numbers are stored row by row, so a plain reshape puts pixel `k` at `(k // 8, k % 8)`.

## Code

```python
import numpy as np
import torch


def to_batch(X):
    t = torch.tensor(X, dtype=torch.float32) / 16.0
    return t.reshape(len(X), 1, 8, 8)
```

## Cost

One copy of `N · 64` numbers: O(N). Memory 4 bytes per pixel instead of 1.

## Another way

`torch.from_numpy(X).float().div(16).view(-1, 1, 8, 8)`. `from_numpy` shares memory with `X`, but `.float()` makes a new tensor (the
dtype changes), so `X` is still safe. Writing `unsqueeze(1)` after `view(-1, 8, 8)` also adds the channel dimension.
