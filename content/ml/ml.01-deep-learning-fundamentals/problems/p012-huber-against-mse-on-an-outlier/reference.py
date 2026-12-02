import numpy as np


def huber(pred, y, delta=1.0):
    e = np.asarray(pred, dtype=float) - np.asarray(y, dtype=float)
    a = np.abs(e)
    return float(np.mean(np.where(a <= delta, 0.5 * e ** 2, delta * (a - 0.5 * delta))))


def huber_grad(pred, y, delta=1.0):
    e = np.asarray(pred, dtype=float) - np.asarray(y, dtype=float)
    return np.clip(e, -delta, delta) / len(e)
