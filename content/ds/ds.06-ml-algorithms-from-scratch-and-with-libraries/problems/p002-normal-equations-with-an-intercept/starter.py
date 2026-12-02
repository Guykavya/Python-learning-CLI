import numpy as np


def add_ones(X):
    return X


def linreg_closed(X, y):
    w = np.linalg.lstsq(X, y, rcond=None)[0]
    return 0.0, w
