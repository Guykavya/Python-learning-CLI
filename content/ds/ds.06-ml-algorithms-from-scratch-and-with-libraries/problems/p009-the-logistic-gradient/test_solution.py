import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from solution import logreg_grad

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


def objective(theta, X, y, C):
    z = np.column_stack([np.ones(len(X)), X]) @ theta
    return 0.5 * theta[1:] @ theta[1:] + C * np.sum(np.logaddexp(0, z) - y * z)


def numerical_grad(theta, X, y, C, h=1e-6):
    g = np.zeros_like(theta)
    for j in range(len(theta)):
        e = np.zeros_like(theta); e[j] = h
        g[j] = (objective(theta + e, X, y, C) - objective(theta - e, X, y, C)) / (2 * h)
    return g


def test_tiny_example():
    g = logreg_grad(np.zeros(3), np.array([[1.0, 2.0], [3.0, 4.0]]), np.array([0, 1]), 1.0)
    assert np.allclose(g, [0.0, -1.0, -1.0]), "at theta = 0 every p is 0.5: gradient = X~.T (0.5 - y) = [0, -1, -1]."


@pytest.mark.parametrize("C", [0.1, 1.0, 10.0])
def test_numerical_gradient(C):
    X, y = classification_data(0, n=80)
    theta = np.random.default_rng(1).normal(0, 0.5, X.shape[1] + 1)
    g = logreg_grad(theta, X, y, C)
    assert np.shape(g) == theta.shape, "return one entry per entry of theta (intercept first)."
    assert np.allclose(g, numerical_grad(theta, X, y, C), rtol=1e-5, atol=1e-5), "the gradient differs from finite differences: C multiplies the loss part, the penalty adds w (not w/C)."


def test_intercept_is_not_penalised():
    X, y = classification_data(1, n=60)
    a = np.array([5.0, 0.0, 0.0, 0.0, 0.0])
    g = logreg_grad(a, X, y, 1.0)
    expected0 = np.sum(1 / (1 + np.exp(-5.0)) - y)
    assert abs(g[0] - expected0) < 1e-9, "the intercept entry is only C * sum(p - y): do not add the penalty to theta[0]."


def test_zero_at_sklearn_solution():
    X, y = classification_data(2)
    sk = LogisticRegression(C=0.5, tol=1e-12, max_iter=10000).fit(X, y)
    g = logreg_grad(np.r_[sk.intercept_, sk.coef_[0]], X, y, 0.5)
    assert np.max(np.abs(g)) < 1e-5, "at scikit-learn's optimum the gradient of the SAME objective must vanish."
