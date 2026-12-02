import numpy as np


def stratified_subset(y, n, seed=0):
    """About n sorted indices with the class proportions of y, reproducible. ValueError if n < 1 or n > len(y)."""
    y = np.asarray(y)
    if not 1 <= n <= len(y):
        raise ValueError(f"n must be between 1 and {len(y)}, got {n}")
    rng = np.random.default_rng(seed)
    chosen = []
    for c in np.unique(y):
        idx = np.where(y == c)[0]
        k = min(len(idx), max(1, round(n * len(idx) / len(y))))
        chosen += rng.choice(idx, k, replace=False).tolist()
    return np.array(sorted(chosen))
