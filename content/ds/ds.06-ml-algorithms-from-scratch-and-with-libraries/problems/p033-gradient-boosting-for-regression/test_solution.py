import numpy as np
import pytest
from sklearn.ensemble import GradientBoostingRegressor

from solution import BoostScratch


def data(seed, n=300):
    r = np.random.default_rng(seed)
    X = r.uniform(-3, 3, (n, 3))
    return X, np.sin(X[:, 0]) * 2 + 0.5 * X[:, 1] ** 2 + r.normal(0, 0.3, n)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_exact_match_leaf5(seed):
    X, y = data(seed)
    Xn, _ = data(seed + 30, n=100)
    ours = BoostScratch(50, 0.1, 3, 5).fit(X, y)
    sk = GradientBoostingRegressor(n_estimators=50, learning_rate=0.1, max_depth=3, min_samples_leaf=5, random_state=0).fit(X, y)
    assert abs(ours.init_ - y.mean()) < 1e-12, "F0 is the mean of y."
    assert np.allclose(ours.predict(X), sk.predict(X), rtol=0, atol=1e-9), "training predictions differ: fit each tree to y - F (residuals), add learning_rate * tree."
    assert np.allclose(ours.predict(Xn), sk.predict(Xn), rtol=0, atol=1e-9), "predictions on new rows differ: predict = init_ + learning_rate * sum of the trees."


@pytest.mark.parametrize("seed", [0, 1])
def test_training_match_leaf1(seed):
    X, y = data(seed)
    ours = BoostScratch(40, 0.2, 2, 1).fit(X, y)
    sk = GradientBoostingRegressor(n_estimators=40, learning_rate=0.2, max_depth=2, random_state=0).fit(X, y)
    assert np.allclose(ours.predict(X), sk.predict(X), atol=1e-9), "training predictions must match for any leaf size (ties only affect new rows)."


def test_staged_predict():
    X, y = data(3)
    ours = BoostScratch(20, 0.1, 3, 5).fit(X, y)
    sk = GradientBoostingRegressor(n_estimators=20, learning_rate=0.1, max_depth=3, min_samples_leaf=5, random_state=0).fit(X, y)
    stages = list(ours.staged_predict(X))
    assert len(stages) == 20, "staged_predict yields once per stage."
    for a, b in zip(stages, sk.staged_predict(X)):
        assert np.allclose(a, b, atol=1e-9), "stage k = init_ + learning_rate * (tree_1 + ... + tree_k)."
    assert np.allclose(stages[-1], ours.predict(X)), "the last stage equals predict."
    first = stages[0]
    stages_again = list(ours.staged_predict(X))
    assert np.array_equal(first, stages_again[0]), "do not modify an array after yielding it (yield a new array each stage)."
