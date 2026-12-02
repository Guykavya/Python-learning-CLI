import numpy as np
import pytest
from sklearn.tree import DecisionTreeRegressor

from solution import RegressionTreeScratch


def reg_data(seed, n=300):
    r = np.random.default_rng(seed)
    X = r.uniform(-3, 3, (n, 3))
    return X, np.sin(X[:, 0]) * 2 + 0.5 * X[:, 1] ** 2 + r.normal(0, 0.3, n)

def sk_preorder(t, i=0):
    """(feature, threshold) of every split node of a fitted sklearn tree_, in pre-order."""
    if t.children_left[i] == -1:
        return []
    return [(int(t.feature[i]), round(float(t.threshold[i]), 6))] + sk_preorder(t, t.children_left[i]) + sk_preorder(t, t.children_right[i])


def test_stump_by_hand():
    X = np.array([[1.0], [2.0], [3.0], [4.0]])
    y = np.array([1.0, 1.0, 5.0, 5.0])
    t = RegressionTreeScratch(max_depth=1).fit(X, y)
    assert t.splits() == [(0, 2.5)], "the variance drops from 4 to 0 by cutting at 2.5."
    assert np.allclose(t.predict(np.array([[0.0], [10.0]])), [1.0, 5.0]), "a leaf predicts the MEAN of its training rows."


@pytest.mark.parametrize("depth,leaf", [(2, 1), (4, 1), (4, 5), (6, 5)])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_sklearn(depth, leaf, seed):
    X, y = reg_data(seed)
    ours = RegressionTreeScratch(max_depth=depth, min_samples_leaf=leaf).fit(X, y)
    sk = DecisionTreeRegressor(max_depth=depth, min_samples_leaf=leaf, random_state=0).fit(X, y)
    assert ours.splits() == sk_preorder(sk.tree_), "different splits: variance gain, float32 inputs, midpoint thresholds, min_samples_leaf on both sides."
    Xn, _ = reg_data(seed + 20, n=100)
    assert np.allclose(ours.predict(Xn), sk.predict(Xn), atol=1e-9), "leaf means differ on new rows."
