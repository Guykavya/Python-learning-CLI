import numpy as np


def normalise(m):
    m = np.asarray(m, dtype=float)
    norms = np.linalg.norm(m, axis=-1, keepdims=True)
    return m / np.where(norms == 0, 1, norms)


def cosine(a, b):
    return float(normalise(a) @ normalise(b))
