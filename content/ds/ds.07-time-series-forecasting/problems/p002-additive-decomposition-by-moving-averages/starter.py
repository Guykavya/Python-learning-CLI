import numpy as np


def decompose(y, m):
    y = np.asarray(y, dtype=float)
    return y, np.zeros(len(y)), np.zeros(len(y))
