import numpy as np


def support_vectors(w, b, X, y, tol=1e-3):
    return np.arange(len(X))


def margin_width(w):
    return 1 / np.linalg.norm(w)
