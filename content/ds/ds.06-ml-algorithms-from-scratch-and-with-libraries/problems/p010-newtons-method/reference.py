import numpy as np
from scipy import special


def logreg_newton(X, y, C=1.0, max_steps=25, tol=1e-10):
    X, y = np.asarray(X, float), np.asarray(y, float)
    Xt = np.column_stack([np.ones(len(X)), X])
    theta = np.zeros(Xt.shape[1])
    reg = np.eye(Xt.shape[1])
    reg[0, 0] = 0.0
    steps = 0
    for _ in range(max_steps):
        p = special.expit(Xt @ theta)
        grad = C * Xt.T @ (p - y) + reg @ theta
        if np.max(np.abs(grad)) < tol:
            break
        H = C * (Xt.T * (p * (1 - p))) @ Xt + reg
        theta = theta - np.linalg.solve(H, grad)
        steps += 1
    return theta, steps
