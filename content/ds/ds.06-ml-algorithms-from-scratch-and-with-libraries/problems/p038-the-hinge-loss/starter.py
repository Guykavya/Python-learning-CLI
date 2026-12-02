import numpy as np


def hinge(w, b, X, y):
    return 1 - np.asarray(y) * (np.asarray(X) @ w + b)


def svm_objective(w, b, X, y, C):
    return float(np.sum(hinge(w, b, X, y)))
