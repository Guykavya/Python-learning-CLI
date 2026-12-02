## Approach

Pairing removes the variation between questions: every difference is the same question answered by two systems. The bootstrap gives an interval for the mean difference without assuming a distribution; the exact sign test asks the cleaner question for yes/no scores: among the questions that **changed**, is the split between better and worse lopsided? With 8 better and 1 worse the probability under "no real change" is 0.039.

## Code

```python
import math

import numpy as np


def bootstrap_ci(values, n_boot: int = 2000, seed: int = 0, level: float = 0.95) -> tuple[float, float]:
    """Resample the per-question scores with replacement; the spread of the means is the uncertainty."""
    v = np.asarray(values, dtype=float)
    rng = np.random.default_rng(seed)
    means = v[rng.integers(0, len(v), size=(n_boot, len(v)))].mean(axis=1)
    lo = (1 - level) / 2
    return float(np.quantile(means, lo)), float(np.quantile(means, 1 - lo))

def sign_test_p(improved: int, worsened: int) -> float:
    """Exact two-sided sign test (McNemar's exact test for yes/no scores): among the questions that CHANGED,
    is the split between better and worse more lopsided than chance?"""
    n = improved + worsened
    if n == 0:
        return 1.0
    k = min(improved, worsened)
    p = sum(math.comb(n, i) for i in range(0, k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def paired_difference(new, base, n_boot=4000, seed=0):
    ids = sorted(set(new) & set(base))
    if not ids:
        raise ValueError("the two runs share no case ids")
    d = np.array([new[i] - base[i] for i in ids], dtype=float)
    lo, hi = bootstrap_ci(d, n_boot, seed)
    return {"n": len(ids), "unmatched": sorted(set(new) ^ set(base)), "mean_diff": float(d.mean()), "ci_low": lo, "ci_high": hi,
            "improved": int((d > 0).sum()), "worsened": int((d < 0).sum()), "ties": int((d == 0).sum()),
            "verdict": "better" if lo > 0 else "worse" if hi < 0 else "unclear"}
```

## Cost

`O(n_boot · n)`.

## Another way

For 0/1 scores the sign test is McNemar's exact test; the bootstrap also works for continuous metrics (latency, token F1). Chapter 6.4 warns about the **trap of many variants**: try twenty changes on the same set and one will look significant by luck, so confirm the winner on the held-out test set.
