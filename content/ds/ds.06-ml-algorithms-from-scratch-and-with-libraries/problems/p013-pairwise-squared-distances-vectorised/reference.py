import numpy as np


def pairwise_sq_dist(A, B):
    A, B = np.asarray(A, float), np.asarray(B, float)
    d2 = (A ** 2).sum(1)[:, None] - 2 * A @ B.T + (B ** 2).sum(1)[None, :]
    return np.maximum(d2, 0)
