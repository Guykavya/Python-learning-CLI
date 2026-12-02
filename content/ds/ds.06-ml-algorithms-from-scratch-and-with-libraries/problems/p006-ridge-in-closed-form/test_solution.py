import numpy as np
import pytest
from sklearn.linear_model import LinearRegression, Ridge

from solution import ridge_closed

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


@pytest.mark.parametrize("alpha", [0.1, 10.0, 1000.0])
@pytest.mark.parametrize("seed", [0, 1])
def test_matches_ridge(alpha, seed):
    X, y = regression_data(seed)
    b, w = ridge_closed(X, y, alpha)
    sk = Ridge(alpha=alpha).fit(X, y)
    assert np.allclose(w, sk.coef_, rtol=0, atol=1e-8), "weights differ from Ridge: solve (Xc.T Xc + alpha I) w = Xc.T yc on CENTRED data."
    assert abs(b - sk.intercept_) < 1e-8, "intercept differs: Ridge does not penalise it; b = mean(y) - mean(X) @ w."


def test_alpha_zero_is_least_squares():
    X, y = regression_data(2)
    b, w = ridge_closed(X, y, 0.0)
    sk = LinearRegression().fit(X, y)
    assert np.allclose(w, sk.coef_, atol=1e-8) and abs(b - sk.intercept_) < 1e-8, "with alpha = 0 ridge is plain least squares."


def test_huge_alpha_keeps_the_mean():
    b, w = ridge_closed(np.array([[0.0], [1.0], [2.0]]), np.array([1.0, 3.0, 5.0]), 1e12)
    assert abs(w[0]) < 1e-9, "a huge penalty pushes the weights to 0."
    assert abs(b - 3.0) < 1e-6, "but the intercept is NOT penalised: it goes to mean(y) = 3, not to 0."
