import numpy as np
import pytest


def make_rare(seed, n=3000):
    """About 10% positives. The signal is real but the class is rare."""
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 5))
    z = 1.3 * X[:, 0] + 0.8 * X[:, 1] - 3.0
    y = (r.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    return X, y


@pytest.fixture(params=[0, 1, 2])
def rare(request):
    return (request.param, *make_rare(request.param))
