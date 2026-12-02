import numpy as np
import pytest
from sklearn.model_selection import train_test_split


def make_data(seed, n=4000):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 8))
    z = 1.2 * X[:, 0] - 0.8 * X[:, 1] + 0.5 * X[:, 2] * X[:, 3]
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return X, y


def ece(y, p, bins=10):
    """Expected calibration error with equal-width bins."""
    y = np.asarray(y)
    idx = np.minimum((p * bins).astype(int), bins - 1)
    total = 0.0
    for b in range(bins):
        m = idx == b
        if m.any():
            total += m.mean() * abs(y[m].mean() - p[m].mean())
    return total


@pytest.fixture(params=[0, 1, 2])
def split(request):
    seed = request.param
    X, y = make_data(seed)
    Xa, Xt, ya, yt = train_test_split(X, y, test_size=0.4, random_state=seed, stratify=y)
    return seed, Xa, Xt, ya, yt
