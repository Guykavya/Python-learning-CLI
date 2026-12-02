import numpy as np


def hinge(w, b, X, y):
    y = np.asarray(y, float)
    if not np.all(np.isin(y, [-1.0, 1.0])):
        raise ValueError("labels must be -1 or +1")
    return np.maximum(0.0, 1 - y * (np.asarray(X, float) @ np.asarray(w, float) + b))


def svm_objective(w, b, X, y, C):
    w = np.asarray(w, float)
    return float(0.5 * w @ w + C * hinge(w, b, X, y).sum())
