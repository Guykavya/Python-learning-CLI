import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from solution import logreg_newton

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


@pytest.mark.parametrize("C", [0.1, 1.0, 10.0])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_sklearn(C, seed):
    X, y = classification_data(seed)
    theta, steps = logreg_newton(X, y, C=C)
    sk = LogisticRegression(C=C, tol=1e-12, max_iter=10000).fit(X, y)
    assert np.shape(theta) == (X.shape[1] + 1,), "theta = (b, w): intercept first, then one weight per column."
    assert abs(theta[0] - sk.intercept_[0]) < 1e-6, "intercept differs: it must NOT be penalised (Hessian and gradient entry 0 have no +1 / +w)."
    assert np.allclose(theta[1:], sk.coef_[0], rtol=0, atol=1e-6), "weights differ: C multiplies the loss part of the gradient AND of the Hessian."
    assert 0 < steps < 15, f"{steps} Newton updates: it should converge in under 15 (quadratic convergence)."


def test_stops_when_already_converged():
    X, y = classification_data(3)
    _, steps_loose = logreg_newton(X, y, C=1.0, tol=1e3)
    assert steps_loose == 0, "if max|grad| < tol at the start, no update is made (check before updating)."
    _, s1 = logreg_newton(X, y, C=1.0, max_steps=2)
    assert s1 == 2, "max_steps caps the number of updates."
