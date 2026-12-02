import numpy as np
import pytest


class SpyModel:
    """Duck-typed model that records every call."""

    def __init__(self):
        self.fit_sizes = []
        self.predict_sizes = []

    def fit(self, X, y):
        self.fit_sizes.append(len(X))
        self.mean_ = float(np.mean(y))
        return self

    def predict(self, X):
        self.predict_sizes.append(len(X))
        return np.full(len(X), self.mean_)


@pytest.fixture
def data():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(60, 3))
    y = X @ np.array([1.0, -2.0, 0.5]) + rng.normal(0, 0.1, 60)
    return X[:45], y[:45], X[45:]
