import numpy as np


def empirical_interval(bt_cal, bt_new, level=0.8):
    if not 0 < level < 1:
        raise ValueError("level must be strictly between 0 and 1")
    a = (1 - level) / 2
    err = np.log(bt_cal["actual"] / bt_cal["forecast"])
    q = err.groupby(bt_cal["horizon"]).quantile([a, 1 - a]).unstack()
    if not set(bt_new["horizon"]).issubset(set(q.index)):
        raise ValueError("bt_new has a horizon that bt_cal does not")
    lo = bt_new["forecast"].to_numpy(dtype=float) * np.exp(q.loc[bt_new["horizon"], a].to_numpy())
    hi = bt_new["forecast"].to_numpy(dtype=float) * np.exp(q.loc[bt_new["horizon"], 1 - a].to_numpy())
    return lo, hi
