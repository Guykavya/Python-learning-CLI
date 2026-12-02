import numpy as np
import pytest
from sklearn.tree import DecisionTreeClassifier

from solution import TreeScratch


def cls_data(seed, n=400):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, 5))
    y = ((X[:, 0] + X[:, 1] ** 2 - X[:, 2] * X[:, 3] + r.normal(0, 0.5, n)) > 0.8).astype(int)
    return X, y

def sk_preorder(t, i=0):
    """(feature, threshold) of every split node of a fitted sklearn tree_, in pre-order."""
    if t.children_left[i] == -1:
        return []
    return [(int(t.feature[i]), round(float(t.threshold[i]), 6))] + sk_preorder(t, t.children_left[i]) + sk_preorder(t, t.children_right[i])


def test_stump_by_hand():
    X = np.array([[1.0, 5.0], [2.0, 1.0], [3.0, 4.0], [4.0, 2.0]])
    y = np.array([0, 0, 1, 1])
    t = TreeScratch(max_depth=1).fit(X, y)
    assert t.splits() == [(0, 2.5)], "feature 0 at the midpoint 2.5 separates the classes perfectly (feature 1 cannot)."
    assert np.allclose(t.predict_proba(np.array([[0.0, 0.0], [9.0, 0.0]])), [[1, 0], [0, 1]]), "each leaf predicts the class shares of its rows: a pure leaf gives [1, 0] or [0, 1]."


@pytest.mark.parametrize("depth", [2, 3])
@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_same_structure_as_sklearn(depth, seed):
    X, y = cls_data(seed)
    ours = TreeScratch(max_depth=depth).fit(X, y)
    sk = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X, y)
    assert ours.splits() == sk_preorder(sk.tree_), (
        "different splits: check float32 inputs, midpoint thresholds (v[i]/2 + v[i+1]/2), x <= threshold goes left, "
        "and the pre-order (node, left subtree, right subtree).")
    Xn, _ = cls_data(seed + 50, n=200)
    assert np.allclose(ours.predict_proba(Xn), sk.predict_proba(Xn), atol=1e-12), "leaf class shares differ on new rows."
    assert np.array_equal(ours.predict(Xn), sk.predict(Xn)), "predicted labels differ from scikit-learn on new rows: the leaf class shares or the splits are different."


@pytest.mark.parametrize("seed", [0, 1, 3])
def test_min_samples_leaf(seed):
    X, y = cls_data(seed)
    ours = TreeScratch(max_depth=3, min_samples_leaf=5).fit(X, y)
    sk = DecisionTreeClassifier(max_depth=3, min_samples_leaf=5, random_state=0).fit(X, y)
    assert ours.splits() == sk_preorder(sk.tree_), "with min_samples_leaf=5 a split is valid only if BOTH children get at least 5 rows."


def test_string_labels_and_full_depth():
    X, y = cls_data(4, n=120)
    labels = np.where(y == 1, "yes", "no")
    t = TreeScratch().fit(X, labels)
    assert list(t.classes_) == ["no", "yes"], "classes_ must be the sorted unique labels of the strings: ['no', 'yes']."
    assert np.all(t.predict(X) == labels), "a tree without limits grows until every leaf is pure: 100% on its training rows."
