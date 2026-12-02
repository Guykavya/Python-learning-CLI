import numpy as np


def _origin_errors(bt):
    return (bt["actual"] - bt["forecast"]).abs().groupby(bt["origin"]).mean()


def skill_ci(bt_model, bt_base, n_boot=4000, seed=0):
    em, eb = _origin_errors(bt_model), _origin_errors(bt_base)
    if len(em) != len(eb) or not (em.index == eb.index).all():
        raise ValueError("compare models on identical origins")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, len(em), (n_boot, len(em)))
    boots = 1 - em.to_numpy()[idx].mean(axis=1) / eb.to_numpy()[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(1 - em.mean() / eb.mean()), float(lo), float(hi)
