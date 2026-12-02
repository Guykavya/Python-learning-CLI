import numpy as np


def ses_fit(y, alpha, level0):
    return np.full(len(y), level0, dtype=float), level0


def ses_forecast(level, h):
    return np.full(h, level)
