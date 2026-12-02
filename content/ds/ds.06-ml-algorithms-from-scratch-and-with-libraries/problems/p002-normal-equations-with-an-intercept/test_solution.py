import numpy as np
import pytest
from sklearn.linear_model import LinearRegression

from solution import add_ones, linreg_closed

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


def test_add_ones():
    X = np.array([[2.0, 3.0], [4.0, 5.0]])
    out = add_ones(X)
    assert out.shape == (2, 3), "add_ones adds ONE column: shape (n, d + 1)."
    assert np.all(out[:, 0] == 1.0) and np.all(out[:, 1:] == X), "the column of ones goes in FRONT, the data follow unchanged."
    assert X.shape == (2, 2), "do not change X itself."


def test_tiny_example():
    b, w = linreg_closed(np.array([[0.0], [1.0], [2.0]]), np.array([1.0, 3.0, 5.0]))
    assert abs(b - 1.0) < 1e-10 and np.allclose(w, [2.0]), "y = 1 + 2x exactly: expected b = 1, w = [2]. Did you forget the column of ones?"


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_matches_sklearn(seed):
    X, y = regression_data(seed)
    b, w = linreg_closed(X, y)
    sk = LinearRegression().fit(X, y)
    assert np.shape(w) == (X.shape[1],), "w must have one weight per column, without the intercept."
    assert abs(b - sk.intercept_) < 1e-8, "the intercept differs from LinearRegression: is the ones column included and is b = theta[0]?"
    assert np.allclose(w, sk.coef_, rtol=0, atol=1e-8), "the weights differ from LinearRegression by more than 1e-8."
