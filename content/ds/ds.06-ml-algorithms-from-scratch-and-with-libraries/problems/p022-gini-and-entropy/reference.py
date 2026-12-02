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
