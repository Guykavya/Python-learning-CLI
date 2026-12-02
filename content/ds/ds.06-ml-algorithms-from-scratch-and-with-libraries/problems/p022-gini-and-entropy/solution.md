## Approach

Both measures are 0 for a pure node and largest for an even mix. Gini is cheaper (no logarithm), entropy is in bits. In practice they
choose almost the same splits.

## Code

```python
import numpy as np


def _shares(counts):
    c = np.asarray(counts, dtype=float)
    if c.size == 0 or np.any(c < 0) or c.sum() == 0:
        raise ValueError("counts must be non-negative with a positive total")
    return c / c.sum()


def gini(counts):
    p = _shares(counts)
    return float(1 - np.sum(p ** 2))


def entropy(counts):
    p = _shares(counts)
    p = p[p > 0]
    return float(-np.sum(p * np.log2(p)) + 0.0)
```

(`+ 0.0` turns a `-0.0` into `0.0`.)

## Cost

`O(K)`.

## Another way

`scipy.stats.entropy(counts, base=2)` computes the entropy from counts directly (it normalises them for you).
