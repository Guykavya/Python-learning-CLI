import numpy as np


def acf(y, nlags):
    y = np.asarray(y, dtype=float)
    d = y - y.mean()
    denom = np.sum(d ** 2)
    out = np.empty(nlags + 1)
    for k in range(nlags + 1):
        out[k] = np.sum(d[k:] * d[: len(d) - k]) / denom
    return out
