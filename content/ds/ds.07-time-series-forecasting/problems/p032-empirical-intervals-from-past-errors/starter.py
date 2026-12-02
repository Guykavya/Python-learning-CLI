import numpy as np


def empirical_interval(bt_cal, bt_new, level=0.8):
    f = bt_new["forecast"].to_numpy(dtype=float)
    return f * 0.9, f * 1.1
