import numpy as np


def cross_entropy_with_logits(z, y):
    z = np.asarray(z, dtype=float)
    y = np.asarray(y)
    m = z.max(axis=1, keepdims=True)
    log_p = z - m - np.log(np.exp(z - m).sum(axis=1, keepdims=True))
    return float(-np.mean(log_p[np.arange(len(y)), y]))
