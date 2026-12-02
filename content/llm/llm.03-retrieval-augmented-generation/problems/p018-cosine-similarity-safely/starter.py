import numpy as np


def normalise(m):
    m = np.asarray(m, dtype=float)
    return m / np.linalg.norm(m, axis=-1, keepdims=True)


def cosine(a, b):
    return float(np.dot(a, b))
