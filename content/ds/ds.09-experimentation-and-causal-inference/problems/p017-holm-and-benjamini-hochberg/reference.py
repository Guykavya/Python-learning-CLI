import numpy as np


def holm(p, alpha=0.05):
    p = np.asarray(p, dtype=float)
    m = len(p)
    reject = np.zeros(m, dtype=bool)
    for rank, idx in enumerate(np.argsort(p, kind="stable")):
        if p[idx] <= alpha / (m - rank):
            reject[idx] = True
        else:
            break
    return reject


def benjamini_hochberg(p, q=0.05):
    p = np.asarray(p, dtype=float)
    m = len(p)
    order = np.argsort(p, kind="stable")
    below = np.flatnonzero(p[order] <= np.arange(1, m + 1) / m * q)
    reject = np.zeros(m, dtype=bool)
    if len(below):
        reject[order[: below.max() + 1]] = True
    return reject
