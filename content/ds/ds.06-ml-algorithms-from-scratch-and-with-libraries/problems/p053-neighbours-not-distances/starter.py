import numpy as np


def knn_indices(Z, k):
    return np.zeros((len(Z), k), dtype=int)


def neighbour_preservation(X, Y, k):
    return 0.0


def gap_ratio(Y, groups):
    return 0.0
