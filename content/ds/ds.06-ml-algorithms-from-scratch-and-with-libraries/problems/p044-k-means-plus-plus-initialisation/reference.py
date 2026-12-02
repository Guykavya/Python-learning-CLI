import numpy as np


def kmeans_pp(X, k, seed):
    X = np.asarray(X, float)
    r = np.random.default_rng(seed)
    centres = [X[r.integers(len(X))]]
    for _ in range(k - 1):
        C = np.array(centres)
        d2 = np.maximum((X ** 2).sum(1)[:, None] - 2 * X @ C.T + (C ** 2).sum(1)[None, :], 0).min(1)
        centres.append(X[r.choice(len(X), p=d2 / d2.sum())])
    return np.array(centres)
