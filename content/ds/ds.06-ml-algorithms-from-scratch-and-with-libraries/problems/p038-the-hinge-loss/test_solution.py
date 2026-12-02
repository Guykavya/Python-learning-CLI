import numpy as np
import pytest
from sklearn.datasets import make_blobs
from sklearn.svm import SVC

from solution import hinge, svm_objective


def test_example():
    w, b = np.array([1.0, 0.0]), 0.0
    X, y = np.array([[2.0, 0.0], [0.5, 0.0], [-1.0, 0.0]]), np.array([1, 1, 1])
    assert np.allclose(hinge(w, b, X, y), [0.0, 0.5, 2.0]), "max(0, 1 - y f(x)): 0 beyond the margin, 0.5 inside the street, 2 on the wrong side."
    assert abs(svm_objective(w, b, X, y, 1.0) - 3.0) < 1e-12, "0.5*|w|^2 + C*sum(hinge) = 0.5 + 2.5."
    assert abs(svm_objective(w, b, X, y, 2.0) - 5.5) < 1e-12, "C multiplies only the hinge part."


def test_negative_class():
    out = hinge(np.array([1.0]), 0.5, np.array([[-3.0], [0.0]]), np.array([-1, -1]))
    assert np.allclose(out, [0.0, 1.5]), "for y = -1 the loss is max(0, 1 + f(x))."


def test_zero_one_labels_are_refused():
    with pytest.raises(ValueError):
        hinge(np.array([1.0]), 0.0, np.array([[1.0]]), np.array([0]))


def test_sklearn_solution_is_the_minimum():
    X, y01 = make_blobs(n_samples=200, centers=[[-1.5, -1], [1.5, 1]], cluster_std=1.2, random_state=0)
    y = np.where(y01 == 1, 1, -1)
    svc = SVC(kernel="linear", C=0.5, tol=1e-8).fit(X, y)
    w, b = svc.coef_[0], svc.intercept_[0]
    best = svm_objective(w, b, X, y, 0.5)
    for dw in ([0.05, 0], [0, -0.05], [0.03, 0.03]):
        assert svm_objective(w + np.array(dw), b, X, y, 0.5) > best, "SVC minimises this objective: any nudge of w must increase it."
