## Approach

A distance in `d` dimensions is a sum of `d` independent squared differences. Its mean grows like `d`, but its spread grows only like
`√d`, so relative to its size the spread shrinks like `1/√d`: all points end up at nearly the same distance.

## Code

```python
import numpy as np


def distance_contrast(d, n, seed):
    P = np.random.default_rng(seed).random((n, d))
    dist = np.sqrt(((P[1:] - P[0]) ** 2).sum(1))
    return float((dist.max() - dist.min()) / dist.min())


def contrast_table(dims, n, seed):
    return [(d, distance_contrast(d, n, seed)) for d in dims]
```

## Cost

`O(n·d)` per dimension.

## Another way

The chapter reports `nearest / farthest` instead; it rises towards 1 (0.015, 0.30, 0.73, 0.90). Both say the same thing. The practical
consequences: k-NN needs few, informative features, or a reduction such as PCA first (section 11).
