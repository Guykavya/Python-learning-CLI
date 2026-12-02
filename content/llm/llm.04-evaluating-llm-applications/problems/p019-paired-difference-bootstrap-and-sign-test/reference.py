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
