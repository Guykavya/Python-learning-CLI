import numpy as np


def als_fit(train, base, n_users, n_items, k=8, lam=0.05, iters=8, seed=0):
    r = np.random.default_rng(seed)
    P, Q = r.normal(0, 0.1, (n_users, k)), r.normal(0, 0.1, (n_items, k))
    return P, Q, [0.0] * iters
