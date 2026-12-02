## Approach

Sort the **absolute values** to find which entries are smallest, take the first `k` positions, and write zeros there in a copy. `argsort`
with `axis=None` flattens the array, so the same code works for a vector and a matrix, and `out.flat[order] = 0` writes through the
flat positions. A stable sort keeps the original order inside a group of ties, which makes the result deterministic.

## Code

```python
import numpy as np


def prune_by_magnitude(weights, fraction):
    """Copy of `weights` with the smallest `fraction` (by absolute value) set to zero. k = int(size * fraction)."""
    if not 0.0 <= fraction < 1.0:
        raise ValueError("fraction must be in [0, 1)")
    out = np.array(weights, dtype=float, copy=True)
    k = int(out.size * fraction)
    if k:
        order = np.argsort(np.abs(out), axis=None, kind="stable")[:k]
        out.flat[order] = 0.0
    return out


def sparsity(weights):
    """Fraction of entries that are exactly zero."""
    return float((np.asarray(weights) == 0).mean())
```

## Complexity

`O(n log n)` time for the sort, `O(n)` memory for the copy and the index array. (`np.argpartition` gets `O(n)` but does not give a
stable order for ties.)

## Another way

A **threshold** version: take the `k`-th smallest magnitude `t` and zero every entry with `abs(w) <= t`. It is simpler, but with ties it
removes more than `k` entries, so the exact count is lost. Per-layer thresholds (prune each layer by the same fraction) differ from the global ranking used here.
