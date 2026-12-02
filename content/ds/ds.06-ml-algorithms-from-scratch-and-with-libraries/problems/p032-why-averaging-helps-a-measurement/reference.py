import numpy as np


def variance_of_average(n_trees, rho, sigma):
    return rho * sigma ** 2 + (1 - rho) * sigma ** 2 / n_trees


def simulate_variance(n_trees, rho, sigma, n_sims, seed):
    r = np.random.default_rng(seed)
    common = r.standard_normal((n_sims, 1))
    own = r.standard_normal((n_sims, n_trees))
    errors = sigma * (np.sqrt(rho) * common + np.sqrt(1 - rho) * own)
    return float(errors.mean(axis=1).var())
