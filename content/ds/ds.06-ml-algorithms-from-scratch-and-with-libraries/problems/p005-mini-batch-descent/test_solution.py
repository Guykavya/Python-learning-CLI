import numpy as np
import pytest
from sklearn.linear_model import LinearRegression

from solution import linreg_minibatch

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


def standardised(seed):
    X, y = regression_data(seed)
    return (X - X.mean(0)) / X.std(0), y


def mse(theta, Z, y):
    return float(np.mean((np.column_stack([np.ones(len(Z)), Z]) @ theta - y) ** 2))


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_close_to_the_optimum(seed):
    Z, y = standardised(seed)
    theta = linreg_minibatch(Z, y, seed=seed)
    assert np.shape(theta) == (Z.shape[1] + 1,), "theta = (b, w1, ..., wd): one more entry than columns."
    best = float(np.mean((LinearRegression().fit(Z, y).predict(Z) - y) ** 2))
    assert mse(theta, Z, y) <= 1.02 * best, "the training MSE must be within 2% of the least-squares optimum: check the gradient (2/len(idx)) and the update sign."
    sk = LinearRegression().fit(Z, y)
    assert np.allclose(theta, np.r_[sk.intercept_, sk.coef_], atol=0.05), "theta should be close to the exact answer (noise level of a few thousandths)."


def test_reproducible_and_seeded():
    Z, y = standardised(0)
    a = linreg_minibatch(Z, y, seed=7)
    np.random.seed(123)
    b = linreg_minibatch(Z, y, seed=7)
    assert np.array_equal(a, b), "same seed must give the same theta, whatever the global np.random state: use np.random.default_rng(seed)."
    c = linreg_minibatch(Z, y, seed=8)
    assert not np.array_equal(a, c), "a different seed must shuffle differently and give a (slightly) different theta."


def test_last_small_batch_is_used():
    Z, y = standardised(1)
    Z, y = Z[:70], y[:70]
    theta = linreg_minibatch(Z, y, batch=32, epochs=1, lr=0.05, seed=0)
    r = np.random.default_rng(0)
    order = r.permutation(70)
    Xt = np.column_stack([np.ones(70), Z])
    t = np.zeros(Xt.shape[1])
    for start in (0, 32, 64):
        idx = order[start:start + 32]
        t -= 0.05 * 2 / len(idx) * Xt[idx].T @ (Xt[idx] @ t - y[idx])
    assert np.allclose(theta, t, atol=1e-12), "with 70 rows and batch 32 an epoch has 3 steps (32, 32, 6 rows), in the shuffled order, dividing by len(idx)."
