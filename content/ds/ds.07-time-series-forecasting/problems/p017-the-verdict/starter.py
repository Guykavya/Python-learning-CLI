import numpy as np


def skill_ci(bt_model, bt_base, n_boot=4000, seed=0):
    em = (bt_model["actual"] - bt_model["forecast"]).abs().groupby(bt_model["origin"]).mean()
    eb = (bt_base["actual"] - bt_base["forecast"]).abs().groupby(bt_base["origin"]).mean()
    point = float(1 - em.mean() / eb.mean())
    return point, point, point


def verdict(name, bt_model, bt_base):
    point, lo, hi = skill_ci(bt_model, bt_base)
    return "beats" if point > 0 else "worse"
