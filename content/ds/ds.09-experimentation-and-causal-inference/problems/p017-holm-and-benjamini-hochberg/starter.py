import numpy as np


def holm(p, alpha=0.05):
    return np.asarray(p) <= alpha / len(p)


def benjamini_hochberg(p, q=0.05):
    return np.asarray(p) <= q
