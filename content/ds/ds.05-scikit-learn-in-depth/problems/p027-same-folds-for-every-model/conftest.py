import numpy as np
import pytest
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold


class RecA(Ridge):
    log = []

    def fit(self, X, y, sample_weight=None):
        RecA.log.append((len(X), round(float(np.asarray(X).sum()), 6)))
        return super().fit(X, y, sample_weight)


class RecB(Ridge):
    log = []

    def fit(self, X, y, sample_weight=None):
        RecB.log.append((len(X), round(float(np.asarray(X).sum()), 6)))
        return super().fit(X, y, sample_weight)


@pytest.fixture
def data():
    rng = np.random.default_rng(0)
    X = rng.normal(size=(120, 3))
    y = X @ np.array([2.0, -1.0, 0.5]) + rng.normal(0, 0.3, 120)
    return X, y, list(KFold(4, shuffle=True, random_state=1).split(X))
