import numpy as np


def ratio_metric_se(clicks, views):
    clicks, views = np.asarray(clicks, float), np.asarray(views, float)
    R = clicks.sum() / views.sum()
    return R, float(np.sqrt(R * (1 - R) / views.sum()))
