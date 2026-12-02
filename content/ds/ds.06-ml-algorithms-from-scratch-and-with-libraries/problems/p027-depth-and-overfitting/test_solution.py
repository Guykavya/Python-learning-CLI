import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

from solution import best_depth, depth_curve


@pytest.fixture(scope="module")
def split():
    d = load_breast_cancer()
    return train_test_split(d.data, d.target, test_size=0.3, random_state=0, stratify=d.target)


def test_curve(split):
    X_tr, X_val, y_tr, y_val = split
    depths = [1, 2, 3, 4, 6, 8, None]
    curve = depth_curve(X_tr, y_tr, X_val, y_val, depths)
    assert [d for d, _, _ in curve] == depths, "one (depth, train, val) tuple per depth, in the given order (None included)."
    train = [t for _, t, _ in curve]
    assert all(a <= b + 1e-12 for a, b in zip(train, train[1:])), "training accuracy can only rise with depth."
    assert train[-1] == 1.0, "an unlimited tree is perfect on its own training rows."
    for d, t, v in curve:
        m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(X_tr, y_tr)
        assert abs(v - m.score(X_val, y_val)) < 1e-12, f"depth {d}: val accuracy must be measured on (X_val, y_val) with random_state=0."
    assert max(v for _, _, v in curve) < 1.0, "validation accuracy stays below the perfect training accuracy: the gap is overfitting."


def test_best_depth_rule():
    curve = [(1, 0.90, 0.85), (2, 0.95, 0.91), (3, 0.99, 0.91), (None, 1.0, 0.88)]
    assert best_depth(curve) == 2, "the best VALIDATION accuracy wins; on a tie the first (shallowest) depth."
    assert best_depth([(None, 1.0, 0.95), (4, 0.99, 0.93)]) is None, "when the unlimited tree (None) has the best validation accuracy, best_depth must return None."
