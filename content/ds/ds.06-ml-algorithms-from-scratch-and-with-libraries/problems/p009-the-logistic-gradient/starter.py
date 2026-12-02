import numpy as np


def logreg_grad(theta, X, y, C):
    Xt = np.column_stack([np.ones(len(X)), X])
    p = 1 / (1 + np.exp(-Xt @ theta))
    return Xt.T @ (p - y)
