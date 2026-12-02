import numpy as np


def agglomerative_average(X):
    n = len(X)
    return np.zeros((n - 1, 4))


def cut(merges, n, k):
    return np.zeros(n, dtype=int)
