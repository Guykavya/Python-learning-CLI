import numpy as np


def hidden_copies(W, b=None, tol=1e-9):
    W = np.asarray(W, dtype=float)
    if W.ndim != 2:
        raise ValueError("W must be a 2-D weight matrix (inputs x hidden units)")
    units = W.T if b is None else np.column_stack([W.T, np.asarray(b, dtype=float)])   # one row per hidden unit
    count = 0
    for i in range(len(units)):
        diffs = np.max(np.abs(units - units[i]), axis=1)
        diffs[i] = np.inf                                  # a unit is not a copy of itself
        if np.min(diffs) <= tol:
            count += 1
    return count
