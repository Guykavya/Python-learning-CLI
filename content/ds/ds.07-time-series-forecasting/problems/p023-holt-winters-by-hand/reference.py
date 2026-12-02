import numpy as np


def holt_winters_additive(y, alpha, beta, gamma, m, level0, trend0, season0, h):
    y = np.asarray(y, dtype=float)
    level, trend, season = float(level0), float(trend0), [float(v) for v in season0]
    fitted = []
    for t, v in enumerate(y):
        s = season[t % m]
        fitted.append(level + trend + s)
        new_level = alpha * (v - s) + (1 - alpha) * (level + trend)
        new_trend = beta * (new_level - level) + (1 - beta) * trend
        season[t % m] = gamma * (v - level - trend) + (1 - gamma) * s
        level, trend = new_level, new_trend
    n = len(y)
    forecast = np.array([level + (k + 1) * trend + season[(n + k) % m] for k in range(h)])
    return np.array(fitted), forecast
