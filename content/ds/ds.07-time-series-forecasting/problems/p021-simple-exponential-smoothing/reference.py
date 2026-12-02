import numpy as np


def ses_fit(y, alpha, level0):
    if not 0.0 <= alpha <= 1.0:
        raise ValueError("alpha must be between 0 and 1")
    level = float(level0)
    one_step = []
    for v in np.asarray(y, dtype=float):
        one_step.append(level)
        level = alpha * v + (1 - alpha) * level
    return np.array(one_step), level


def ses_forecast(level, h):
    return np.full(h, float(level))
