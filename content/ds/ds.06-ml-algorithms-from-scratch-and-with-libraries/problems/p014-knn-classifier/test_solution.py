import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

from solution import KNN

@pytest.fixture(scope="module")
def cancer():
    d = load_breast_cancer()
    X_tr, X_te, y_tr, y_te = train_test_split(d.data, d.target, test_size=0.3, random_state=0, stratify=d.target)
    sc = StandardScaler().fit(X_tr)
    return sc.transform(X_tr), sc.transform(X_te), y_tr, y_te


def test_tiny_example():
    X, y = np.array([[0.0], [1.0], [2.0], [10.0]]), np.array(["a", "a", "b", "b"])
    m = KNN(3).fit(X, y)
    assert list(m.classes_) == ["a", "b"], "classes_ must be the sorted unique labels: ['a', 'b']."
    assert np.allclose(m.predict_proba(np.array([[1.2]])), [[2 / 3, 1 / 3]]), "the 3 nearest of 1.2 are 1, 2 and 0: two a, one b."
    assert KNN(2).fit(X, y).predict(np.array([[1.6]]))[0] == "a", "a 1-1 tie goes to the class first in classes_ (np.argmax picks the first maximum)."


@pytest.mark.parametrize("k", [1, 4, 5, 15])
def test_matches_sklearn(cancer, k):
    X_tr, X_te, y_tr, y_te = cancer
    ours = KNN(k).fit(X_tr, y_tr)
    sk = KNeighborsClassifier(n_neighbors=k, algorithm="brute").fit(X_tr, y_tr)
    assert np.allclose(ours.predict_proba(X_te), sk.predict_proba(X_te), atol=1e-12), f"k={k}: probabilities differ: share of each class among the k nearest training rows."
    assert np.array_equal(ours.predict(X_te), sk.predict(X_te)), f"k={k}: predictions differ (with even k, check the tie rule)."


def test_k1_is_perfect_on_training_rows(cancer):
    X_tr, _, y_tr, _ = cancer
    assert np.mean(KNN(1).fit(X_tr, y_tr).predict(X_tr) == y_tr) == 1.0, "with k = 1 each training row is its own nearest neighbour."
