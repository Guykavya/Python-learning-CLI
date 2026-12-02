import numpy as np


def logreg_newton(X, y, C=1.0, max_steps=25, tol=1e-10):
    theta = np.zeros(X.shape[1] + 1)
    return theta, 0
