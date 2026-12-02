import math

import numpy as np


def shapley_exact(f, x, background):
    x, B = np.asarray(x, dtype=float), np.asarray(background, dtype=float)
    d = len(x)
    M = 1 << d
    subsets = np.arange(M)
    mask = ((subsets[:, None] >> np.arange(d)) & 1).astype(bool)             # True = the feature keeps x's value
    Z = np.where(mask[:, None, :], x[None, None, :], B[None, :, :])           # (M, rows, d)
    v = np.asarray(f(Z.reshape(-1, d))).reshape(M, len(B)).mean(axis=1)       # v(S) for every coalition
    size = mask.sum(axis=1)
    w = np.array([math.factorial(s) * math.factorial(d - s - 1) / math.factorial(d) for s in range(d)])
    phi = np.zeros(d)
    for i in range(d):
        without = subsets[~mask[:, i]]
        phi[i] = np.sum(w[size[without]] * (v[without | (1 << i)] - v[without]))
    return phi, float(v[0]), float(v[M - 1])
