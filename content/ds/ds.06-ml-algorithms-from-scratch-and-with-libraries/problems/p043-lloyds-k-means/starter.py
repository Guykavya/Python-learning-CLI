import numpy as np


def kmeans_lloyd(X, init_centres, max_iter=300):
    C = np.array(init_centres, float)
    labels = np.zeros(len(X), dtype=int)
    return labels, C, 0.0, 0
