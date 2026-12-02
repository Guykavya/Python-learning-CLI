import numpy as np
import pytest
from sklearn.feature_selection import f_regression


@pytest.fixture(scope="module")
def planted():
    """300 rows, 30 columns: only columns 0, 1, 2 carry signal."""
    rng = np.random.default_rng(0)
    X = rng.normal(size=(300, 30))
    y = 3 * X[:, 0] - 2 * X[:, 1] + 1.5 * X[:, 2] + rng.normal(0, 0.5, 300)
    return X, y


def make_spy(log):
    """A score function that records how many rows it is shown. A plain function is shared (not copied) by clone()."""
    def score(X, y):
        log.append(len(X))
        return f_regression(X, y)
    return score
