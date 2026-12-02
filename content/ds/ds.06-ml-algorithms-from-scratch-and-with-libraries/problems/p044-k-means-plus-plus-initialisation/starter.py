import numpy as np


def kmeans_pp(X, k, seed):
    r = np.random.default_rng(seed)
    return X[r.choice(len(X), k, replace=False)]
