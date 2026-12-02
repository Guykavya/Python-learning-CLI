import numpy as np


def obf_boundaries(K, alpha=0.05, sims=20_000, seed=0):
    r = np.random.default_rng(seed)
    k = np.arange(1, K + 1)
    S = r.normal(size=(sims, K)).cumsum(axis=1)
    Z = np.abs(S) / np.sqrt(k)
    c = np.quantile((Z * np.sqrt(k / K)).max(axis=1), 1 - alpha)
    return c * np.sqrt(K / k)
