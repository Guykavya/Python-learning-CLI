import numpy as np


def best_split(x, y):
    v = np.unique(x)
    return float(v[0]), 0.0
