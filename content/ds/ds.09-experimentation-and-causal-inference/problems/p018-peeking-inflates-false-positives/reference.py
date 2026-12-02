import numpy as np


def peeking_false_positive_rate(K, per_look=200, sims=4000, crit=1.96, seed=0):
    r = np.random.default_rng(seed)
    d = r.normal(size=(sims, K)) * np.sqrt(per_look)
    z = d.cumsum(axis=1) / np.sqrt(per_look * np.arange(1, K + 1))
    return float((np.abs(z) > crit).any(axis=1).mean())
