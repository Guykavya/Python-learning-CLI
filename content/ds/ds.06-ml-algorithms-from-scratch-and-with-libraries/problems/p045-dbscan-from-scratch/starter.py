import numpy as np


def dbscan_scratch(X, eps, min_samples):
    return np.zeros(len(X), dtype=int), np.ones(len(X), dtype=bool)
