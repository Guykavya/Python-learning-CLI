import numpy as np


def holt_winters_additive(y, alpha, beta, gamma, m, level0, trend0, season0, h):
    y = np.asarray(y, dtype=float)
    return np.full(len(y), float(level0)), np.full(h, float(level0))
