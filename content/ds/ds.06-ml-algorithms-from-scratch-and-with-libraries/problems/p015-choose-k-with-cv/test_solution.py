import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from solution import best_k, train_accuracy


@pytest.fixture(scope="module")
def data():
    d = load_breast_cancer()
    X_tr, _, y_tr, _ = train_test_split(d.data, d.target, test_size=0.3, random_state=0, stratify=d.target)
    return X_tr, y_tr


def test_k1_memorises(data):
    X, y = data
    assert train_accuracy(X, y, 1) == 1.0, "k = 1 on its own training rows: each row is its own nearest neighbour, accuracy 1.0."
    assert train_accuracy(X, y, 51) < 1.0, "a large k smooths, so it cannot be perfect on the training rows."


def test_best_k(data):
    X, y = data
    ks = [1, 3, 5, 9, 15, 25, 51]
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    best, scores = best_k(X, y, ks, cv)
    assert set(scores) == set(ks), "scores must have one entry per k."
    ref = {k: cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(k)), X, y, cv=cv).mean() for k in ks}
    for k in ks:
        assert abs(scores[k] - ref[k]) < 1e-12, f"k={k}: the CV score differs: scaler INSIDE the pipeline, the given cv, the mean of the fold scores."
    assert scores[best] == max(scores.values()), "best must be the k with the highest mean CV accuracy."
    assert best != 1 and scores[1] < train_accuracy(X, y, 1), "k = 1 is perfect on training rows but not the best in CV: that gap is overfitting."


def test_tie_goes_to_the_smallest_k():
    X = np.array([[0.0], [0.1], [0.2], [1.0], [1.1], [1.2]] * 5)
    y = np.array([0, 0, 0, 1, 1, 1] * 5)
    best, scores = best_k(X, y, [3, 1], cv=3)
    assert scores[1] == scores[3] == 1.0 and best == 1, "on a tie return the smallest k, whatever the order of ks."
