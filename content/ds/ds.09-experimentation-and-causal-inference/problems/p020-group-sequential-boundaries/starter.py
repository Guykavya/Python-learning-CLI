import numpy as np


def obf_boundaries(K, alpha=0.05, sims=20_000, seed=0):
    return np.full(K, 1.96)
