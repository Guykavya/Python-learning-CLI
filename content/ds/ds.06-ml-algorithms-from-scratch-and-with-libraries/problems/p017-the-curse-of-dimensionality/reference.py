import numpy as np


def distance_contrast(d, n, seed):
    P = np.random.default_rng(seed).random((n, d))
    dist = np.sqrt(((P[1:] - P[0]) ** 2).sum(1))
    return float((dist.max() - dist.min()) / dist.min())


def contrast_table(dims, n, seed):
    return [(d, distance_contrast(d, n, seed)) for d in dims]
