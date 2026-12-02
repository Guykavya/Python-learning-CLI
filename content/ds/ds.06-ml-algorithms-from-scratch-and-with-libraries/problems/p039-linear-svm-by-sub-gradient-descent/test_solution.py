import numpy as np
import pytest
from sklearn.datasets import make_blobs
from sklearn.svm import SVC

from solution import linear_svm_subgradient

def svm_data(seed):
    return make_blobs(n_samples=200, centers=[[-1.5, -1], [1.5, 1]], cluster_std=1.2, random_state=seed)


def objective(w, b, X, y, C):
    y = np.where(y > 0, 1.0, -1.0)
    return 0.5 * w @ w + C * np.maximum(0, 1 - y * (X @ w + b)).sum()


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_close_to_svc(seed):
    X, y = svm_data(seed)
    w, b = linear_svm_subgradient(X, y, C=0.5, iters=20000)
    svc = SVC(kernel="linear", C=0.5, tol=1e-8).fit(X, y)
    ours, best = objective(np.asarray(w), float(b), X, y, 0.5), objective(svc.coef_[0], svc.intercept_[0], X, y, 0.5)
    assert ours <= best * 1.01, f"objective {ours:.4f} vs SVC {best:.4f}: check the sub-gradient (w - C*sum over violators of y*x) and the averaging."
    agree = np.mean(np.sign(X @ w + b) == np.sign(svc.decision_function(X)))
    assert agree >= 0.98, f"only {agree:.3f} of the predictions agree with SVC."


def test_labels_minus_one_plus_one_work_too():
    X, y = svm_data(0)
    a = linear_svm_subgradient(X, y, C=0.5, iters=4000)
    b = linear_svm_subgradient(X, np.where(y == 1, 1, -1), C=0.5, iters=4000)
    assert np.allclose(a[0], b[0]) and np.isclose(a[1], b[1]), "0/1 and -1/+1 labels must give the same model (convert with np.where(y > 0, 1, -1))."


def test_averaging_steadies_the_answer():
    X, y = svm_data(1)
    w1, b1 = linear_svm_subgradient(X, y, C=0.5, iters=20000)
    w2, b2 = linear_svm_subgradient(X, y, C=0.5, iters=20001)
    assert np.allclose(w1, w2, atol=1e-3), "one more step barely moves an AVERAGED iterate; a raw last iterate jumps around the corner of the hinge."
