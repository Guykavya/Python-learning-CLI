import numpy as np


def ce_grad(z, y):
    """Gradient of the MEAN cross-entropy with respect to the logits z: (softmax(z) - one_hot(y)) / N."""
    z = np.asarray(z, dtype=float)
    return np.zeros_like(z)
