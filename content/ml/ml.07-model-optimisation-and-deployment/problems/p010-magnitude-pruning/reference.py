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
