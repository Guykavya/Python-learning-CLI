import numpy as np
import pytest
from sklearn.linear_model import LinearRegression

from solution import linreg_gd

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_the_exact_answer(seed):
    X, y = regression_data(seed)
    b, w, n = linreg_gd(X, y)
    sk = LinearRegression().fit(X, y)
    assert np.all(np.isfinite(w)), "the weights blew up: standardise the columns before gradient descent."
    assert np.allclose(w, sk.coef_, rtol=0, atol=1e-6), "weights differ: after descent on z, convert back with w = w_z / sigma."
    assert abs(b - sk.intercept_) < 1e-6, "intercept differs: b = b_z - sum(w_z * mu / sigma)."


def test_stops_on_the_gradient():
    X, y = regression_data(0)
    _, _, n = linreg_gd(X, y, lr=0.1, epochs=10000, tol=1e-10)
    assert n < 2000, f"took {n} epochs: on standardised data it converges in a few hundred; stop when max|grad| < tol."
    _, _, n_loose = linreg_gd(X, y, lr=0.1, epochs=10000, tol=1e-3)
    assert n_loose < n, "a looser tol must stop earlier: is tol used in the stopping rule?"
    _, _, n_cap = linreg_gd(X, y, lr=0.1, epochs=7, tol=1e-10)
    assert n_cap == 7, "with epochs=7 the loop runs exactly 7 steps and returns n_epochs = 7."


def test_constant_column_does_not_crash():
    X, y = regression_data(1)
    X = np.column_stack([X, np.full(len(X), 3.0)])
    b, w, _ = linreg_gd(X, y)
    assert np.all(np.isfinite(w)) and abs(w[-1]) < 1e-9, "a constant column has sigma 0: keep sigma = 1 for it (its weight stays 0)."
