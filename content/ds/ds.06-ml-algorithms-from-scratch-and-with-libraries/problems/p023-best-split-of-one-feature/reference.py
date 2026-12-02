import numpy as np


def best_split(x, y):
    x = np.asarray(x, float)
    classes, y_idx = np.unique(y, return_inverse=True)
    order = np.argsort(x, kind="stable")
    xs = x[order]
    Y = np.eye(len(classes))[y_idx[order]]
    n = len(x)
    left = np.cumsum(Y, axis=0)[:-1]
    right = Y.sum(0) - left
    nl = np.arange(1, n, dtype=float)
    nr = n - nl
    g_left = 1 - ((left / nl[:, None]) ** 2).sum(1)
    g_right = 1 - ((right / nr[:, None]) ** 2).sum(1)
    parent = 1 - ((Y.sum(0) / n) ** 2).sum()
    gain = parent - (nl * g_left + nr * g_right) / n
    valid = xs[1:] > xs[:-1]
    if not valid.any():
        return None, 0.0
    gain[~valid] = -np.inf
    i = int(np.argmax(gain))
    return float(xs[i] / 2 + xs[i + 1] / 2), float(gain[i])
