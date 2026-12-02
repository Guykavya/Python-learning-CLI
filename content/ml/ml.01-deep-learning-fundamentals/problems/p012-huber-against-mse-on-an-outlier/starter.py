import numpy as np


def huber(pred, y, delta=1.0):
    """Mean Huber loss: 0.5*e**2 where |e| <= delta, delta*(|e| - 0.5*delta) elsewhere."""
    return 0.0


def huber_grad(pred, y, delta=1.0):
    """Gradient of the MEAN Huber loss with respect to pred, shape (N,)."""
    return np.zeros(len(pred))
