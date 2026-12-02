import numpy as np


def unbroadcast(grad, shape):
    grad = np.asarray(grad)
    while grad.ndim > len(shape):                      # axes NumPy added on the left
        grad = grad.sum(axis=0)
    for ax, n in enumerate(shape):                     # axes of size 1 that were stretched
        if n == 1 and grad.shape[ax] != 1:
            grad = grad.sum(axis=ax, keepdims=True)
    return grad
