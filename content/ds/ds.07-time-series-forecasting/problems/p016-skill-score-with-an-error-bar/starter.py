import numpy as np


def skill_ci(bt_model, bt_base, n_boot=4000, seed=0):
    em = (bt_model["actual"] - bt_model["forecast"]).abs().mean()
    eb = (bt_base["actual"] - bt_base["forecast"]).abs().mean()
    point = 1 - em / eb
    return point, point, point
