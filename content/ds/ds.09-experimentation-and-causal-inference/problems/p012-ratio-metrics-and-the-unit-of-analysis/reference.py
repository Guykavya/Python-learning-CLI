import numpy as np


def ratio_metric_se(clicks, views):
    c, v = np.asarray(clicks, dtype=float), np.asarray(views, dtype=float)
    n = len(c)
    R = c.sum() / v.sum()
    var = (np.var(c, ddof=1) - 2 * R * np.cov(c, v)[0, 1] + R ** 2 * np.var(v, ddof=1)) / n
    return float(R), float(np.sqrt(var) / v.mean())
