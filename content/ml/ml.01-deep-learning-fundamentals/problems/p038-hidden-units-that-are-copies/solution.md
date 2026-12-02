## Approach

Make one row per unit (`W.T`, plus the bias), then for each unit ask: is any **other** row within `tol`? Counting units with a twin
(not pairs) gives "how many units are wasted copies": 16 for a fully symmetric layer of 16, 0 for a healthy one.

## Code

```python
import numpy as np


def hidden_copies(W, b=None, tol=1e-9):
    W = np.asarray(W, dtype=float)
    if W.ndim != 2:
        raise ValueError("W must be a 2-D weight matrix (inputs x hidden units)")
    units = W.T if b is None else np.column_stack([W.T, np.asarray(b, dtype=float)])
    count = 0
    for i in range(len(units)):
        diffs = np.max(np.abs(units - units[i]), axis=1)
        diffs[i] = np.inf
        if np.min(diffs) <= tol:
            count += 1
    return count
```

## Why constant initialisation never recovers

With every weight equal, unit `j`'s pre-activation is the same for every `j`, so its activation, its outgoing weight, and therefore
its gradient are the same too. Gradient descent applies the same update to identical numbers and they stay identical. The chapter
measured a largest difference of exactly `0.0e+00` after 10 epochs. Only randomness breaks the symmetry.

## Cost

`O(H² · inputs)` for `H` hidden units. Fine for hundreds of units; for very wide layers you could round the rows and group them with
a dictionary instead.

## Another way

The chapter's quick version, `np.max(np.abs(W - W[:, [0]]))`, measures how far the units are from unit 0. One number is enough to
spot a fully symmetric layer, but it misses partial copies.
