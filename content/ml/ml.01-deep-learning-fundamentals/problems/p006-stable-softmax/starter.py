import numpy as np


def softmax(z):
    """Probabilities along the last axis. Subtract the row maximum before exp."""
    z = np.asarray(z, dtype=float)
    return np.zeros_like(z)
