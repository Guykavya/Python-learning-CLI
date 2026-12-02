import numpy as np


def ce_grad(z, y):
    z = np.asarray(z, dtype=float)
    y = np.asarray(y)
    e = np.exp(z - z.max(axis=1, keepdims=True))
    p = e / e.sum(axis=1, keepdims=True)
    p[np.arange(len(y)), y] -= 1.0
    return p / len(y)
