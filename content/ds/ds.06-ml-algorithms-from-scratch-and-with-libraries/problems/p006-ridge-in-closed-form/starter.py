import numpy as np


def ridge_closed(X, y, alpha):
    Xt = np.column_stack([np.ones(len(X)), X])
    theta = np.linalg.solve(Xt.T @ Xt + alpha * np.eye(Xt.shape[1]), Xt.T @ y)   # penalises the intercept too
    return theta[0], theta[1:]
