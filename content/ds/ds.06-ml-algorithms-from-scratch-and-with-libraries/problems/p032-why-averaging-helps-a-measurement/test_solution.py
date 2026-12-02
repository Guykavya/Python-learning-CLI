import numpy as np
import pytest

from solution import simulate_variance, variance_of_average


def test_formula():
    assert abs(variance_of_average(1, 0.3, 2.0) - 4.0) < 1e-12, "one tree: the variance is sigma^2."
    assert abs(variance_of_average(100, 0.3, 2.0) - 1.228) < 1e-12, "rho*sigma^2 + (1 - rho)*sigma^2/n."
    assert abs(variance_of_average(10 ** 9, 0.3, 2.0) - 1.2) < 1e-6, "with endless trees only the floor rho*sigma^2 remains."
    assert abs(variance_of_average(50, 0.0, 1.0) - 0.02) < 1e-12, "independent trees: sigma^2 / n."


@pytest.mark.parametrize("n_trees,rho", [(1, 0.5), (10, 0.0), (10, 0.3), (50, 0.6)])
def test_simulation_agrees(n_trees, rho):
    sim = simulate_variance(n_trees, rho, 1.5, 20000, seed=0)
    exact = variance_of_average(n_trees, rho, 1.5)
    assert abs(sim / exact - 1) < 0.10, f"simulation {sim:.4f} vs formula {exact:.4f}: use sqrt(rho) * common + sqrt(1 - rho) * own."


def test_correlation_of_the_simulated_trees():
    sim_many = simulate_variance(200, 0.4, 1.0, 20000, seed=1)
    assert abs(sim_many - 0.4) < 0.04, "200 trees with rho = 0.4: the variance cannot fall below 0.4 (the shared part never averages out)."
    assert simulate_variance(10, 0.3, 1.0, 5000, seed=3) == simulate_variance(10, 0.3, 1.0, 5000, seed=3), "same seed, same result."
