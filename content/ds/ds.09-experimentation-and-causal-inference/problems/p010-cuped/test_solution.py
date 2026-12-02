import numpy as np
import pytest

from solution import cuped


def experiment(rng, n=800, effect=2.0):
    x = rng.normal(100, 30, n)
    t = np.r_[np.zeros(n // 2, bool), np.ones(n // 2, bool)]
    y = 0.7 * (x - 100) + rng.normal(0, 20, n) + effect * t
    return x, y, t


def test_the_formula():
    rng = np.random.default_rng(0)
    x, y, t = experiment(rng)
    theta = np.cov(y, x)[0, 1] / np.var(x, ddof=1)
    assert np.allclose(cuped(y, x, t), y - theta * (x - x.mean())), "y_adj = y - theta (x - mean x), theta = Cov(y, x) / Var(x) from the POOLED data."
    assert abs(cuped(y, x, t).mean() - y.mean()) < 1e-9, "the adjustment does not move the overall mean."


def test_unbiased_and_less_noisy():
    rng = np.random.default_rng(3)
    raw, adj = [], []
    for _ in range(500):
        x, y, t = experiment(rng)
        ya = cuped(y, x, t)
        raw.append(y[t].mean() - y[~t].mean())
        adj.append(ya[t].mean() - ya[~t].mean())
    assert abs(np.mean(adj) - 2.0) < 0.15, f"the mean CUPED estimate over 500 experiments is {np.mean(adj):.3f}: it must stay unbiased (true effect 2.0)."
    assert np.std(adj) < 0.8 * np.std(raw), f"the spread of the estimate must fall by about sqrt(1 - rho^2): {np.std(adj):.3f} against {np.std(raw):.3f}."
    assert 0.6 < np.std(adj) / np.std(raw) < 0.85, f"the ratio of spreads is {np.std(adj) / np.std(raw):.2f}: it should be about sqrt(1 - rho^2), so check theta = cov(y, x) / var(x) and that you subtract theta * (x - mean of x)."


def test_refuses_a_covariate_the_treatment_could_have_changed():
    rng = np.random.default_rng(4)
    t = np.r_[np.zeros(500, bool), np.ones(500, bool)]
    x_after = rng.normal(0, 1, 1000) + 1.5 * t
    with pytest.raises(ValueError, match="pre-treatment"):
        cuped(rng.normal(size=1000), x_after, t)


def test_a_balanced_covariate_is_accepted_and_max_z_is_a_parameter():
    rng = np.random.default_rng(5)
    x, y, t = experiment(rng)
    cuped(y, x, t)
    x_shift = x + 6.0 * t
    with pytest.raises(ValueError):
        cuped(y, x_shift, t)
    cuped(y, x_shift, t, max_z=100)
