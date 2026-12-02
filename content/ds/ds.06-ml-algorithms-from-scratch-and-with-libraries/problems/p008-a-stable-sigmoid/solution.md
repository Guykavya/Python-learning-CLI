## Approach

Split by sign: for `z ≥ 0`, `e^(−z)` is at most 1; for `z < 0`, `e^z` is below 1. Each formula only sees the numbers it can handle.
Boolean indexing (not `np.where`) makes sure the unsafe formula is never evaluated.

## Code

```python
import numpy as np


def sigmoid(z):
    z = np.asarray(z, dtype=float)
    out = np.empty_like(z)
    pos = z >= 0
    out[pos] = 1 / (1 + np.exp(-z[pos]))
    ez = np.exp(z[~pos])
    out[~pos] = ez / (1 + ez)
    return out
```

## Cost

Two passes over the array.

## Another way

`scipy.special.expit` does exactly this in compiled code; the chapter uses it. For the log loss, the companion trick is
`np.logaddexp(0, z) − y·z` instead of `log(sigmoid(z))`, which would give `log(0) = −inf`.
