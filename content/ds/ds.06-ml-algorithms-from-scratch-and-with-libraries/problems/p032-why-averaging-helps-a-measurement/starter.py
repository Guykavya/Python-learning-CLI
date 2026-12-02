import numpy as np


def variance_of_average(n_trees, rho, sigma):
    return sigma ** 2 / n_trees


def simulate_variance(n_trees, rho, sigma, n_sims, seed):
    r = np.random.default_rng(seed)
    errors = sigma * r.standard_normal((n_sims, n_trees))
    return float(errors.mean(1).var())
