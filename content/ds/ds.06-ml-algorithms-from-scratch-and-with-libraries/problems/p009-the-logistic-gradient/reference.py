import numpy as np
from scipy import special


def logreg_grad(theta, X, y, C):
    theta = np.asarray(theta, float)
    Xt = np.column_stack([np.ones(len(X)), np.asarray(X, float)])
    p = special.expit(Xt @ theta)
    grad = C * Xt.T @ (p - np.asarray(y, float))
    grad[1:] += theta[1:]
    return grad
