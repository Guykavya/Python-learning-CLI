import numpy as np
import pytest
from sklearn.datasets import make_blobs
from sklearn.svm import SVC

from solution import margin_width, support_vectors

def svm_data(seed):
    return make_blobs(n_samples=200, centers=[[-1.5, -1], [1.5, 1]], cluster_std=1.2, random_state=seed)


def test_example():
    w, b = np.array([1.0, 0.0]), 0.0
    X = np.array([[2.0, 0.0], [1.0, 0.0], [0.5, 0.0], [-3.0, 0.0]])
    y = np.array([1, 1, 1, 0])
    assert list(support_vectors(w, b, X, y)) == [1, 2], "margins y*f(x) are 2, 1, 0.5, 3: points ON (1) or INSIDE (0.5) the margin are support vectors."
    assert abs(margin_width(w) - 2.0) < 1e-12, "the street is 2/|w| wide."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_same_set_as_svc(seed):
    X, y = svm_data(seed)
    svc = SVC(kernel="linear", C=0.5, tol=1e-8).fit(X, y)
    sv = support_vectors(svc.coef_[0], svc.intercept_[0], X, y)
    assert set(np.asarray(sv).tolist()) == set(svc.support_.tolist()), "same indices as SVC.support_: y*f(x) <= 1 + tol, with labels converted to -1/+1."
    assert list(sv) == sorted(sv), "return the indices sorted."


def test_moving_a_non_support_vector_changes_nothing():
    X, y = svm_data(0)
    svc = SVC(kernel="linear", C=0.5, tol=1e-8).fit(X, y)
    sv = set(support_vectors(svc.coef_[0], svc.intercept_[0], X, y).tolist())
    far = next(i for i in range(len(X)) if i not in sv)
    X2 = X.copy()
    X2[far] += (1 if y[far] == 1 else -1) * np.array([2.0, 1.3])           # push it further from the street
    svc2 = SVC(kernel="linear", C=0.5, tol=1e-8).fit(X2, y)
    assert np.allclose(svc.coef_, svc2.coef_, atol=1e-4), "moving a point that is not a support vector, away from the street, does not change w."
