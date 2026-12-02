## Approach

A unit is a column. It is dead when the column is all zeros, which `np.all(H == 0, axis=0)` tests for every column at once. The
fraction of `True` values is the mean of that boolean vector.

## Code

```python
import numpy as np


def dead_units(H):
    H = np.asarray(H)
    return float(np.mean(np.all(H == 0, axis=0)))
```

## Cost

`O(N · units)`, one pass over `H`.

## Another way

`np.mean(H.max(axis=0) == 0)`: a column of non-negative numbers is all zero exactly when its maximum is 0. In a real network you would
compute this on a large batch: with too few rows a rarely-firing unit can look dead by chance.
