## Approach

The cross term `a·b` for all pairs is one matrix product, `A @ B.T`, done by optimised BLAS code. The two norm terms are vectors that
broadcasting spreads across the table.

## Code

```python
import numpy as np


def pairwise_sq_dist(A, B):
    A, B = np.asarray(A, float), np.asarray(B, float)
    d2 = (A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :]
    return np.maximum(d2, 0)
```

## Cost

`O(nA·nB·d)` arithmetic like the loops, but in compiled code: about a hundred times faster.

## Another way

`((A[:, None, :] - B[None, :, :]) ** 2).sum(2)` is exact and also loop-free, but builds an `nA × nB × d` array (memory heavy for big
inputs). The identity loses a little precision when points are far from the origin and close to each other; centring the data first helps.
