import numpy as np


def support_vectors(w, b, X, y, tol=1e-3):
    yy = np.where(np.asarray(y) > 0, 1.0, -1.0)
    margins = yy * (np.asarray(X, float) @ np.asarray(w, float) + b)
    return np.flatnonzero(margins <= 1 + tol)


def margin_width(w):
    return float(2 / np.linalg.norm(w))
