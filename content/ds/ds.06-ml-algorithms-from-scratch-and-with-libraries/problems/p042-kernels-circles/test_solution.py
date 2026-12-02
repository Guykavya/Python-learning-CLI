import numpy as np
import pytest
from sklearn.base import clone
from sklearn.datasets import make_circles
from sklearn.metrics.pairwise import rbf_kernel
from sklearn.model_selection import cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from solution import circle_classifier, rbf_kernel_matrix


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_rbf_separates_circles(seed):
    X, y = make_circles(400, noise=0.1, factor=0.5, random_state=seed)
    model = circle_classifier()
    assert not hasattr(model, "classes_") and not hasattr(model[-1], "support_"), "return an UNFITTED pipeline; the test fits it."
    acc = cross_val_score(model, X, y, cv=5).mean()
    lin = cross_val_score(make_pipeline(StandardScaler(), SVC(kernel="linear")), X, y, cv=5).mean()
    assert lin <= 0.7, "sanity check: a straight line cannot separate two circles."
    assert acc >= 0.95, f"CV accuracy {acc:.3f}: use an RBF kernel (and keep the scaler)."


def test_kernel_values():
    K = rbf_kernel_matrix(np.array([[0.0, 0.0]]), np.array([[0.0, 0.0], [1.0, 0.0]]), 1.0)
    assert np.allclose(K, [[1.0, np.exp(-1)]]), "K = exp(-gamma * squared distance): 1 for identical points."
    r = np.random.default_rng(0)
    A, B = r.normal(size=(30, 4)), r.normal(size=(20, 4))
    assert np.allclose(rbf_kernel_matrix(A, B, 0.3), rbf_kernel(A, B, gamma=0.3), atol=1e-12), "must equal sklearn.metrics.pairwise.rbf_kernel."


def test_precomputed_kernel_gives_the_same_svm():
    X, y = make_circles(300, noise=0.1, factor=0.5, random_state=5)
    X_tr, X_te, y_tr = X[:200], X[200:], y[:200]
    gamma = 2.0
    pre = SVC(kernel="precomputed", C=1.0).fit(rbf_kernel_matrix(X_tr, X_tr, gamma), y_tr)
    rbf = SVC(kernel="rbf", gamma=gamma, C=1.0).fit(X_tr, y_tr)
    pred = pre.predict(rbf_kernel_matrix(X_te, X_tr, gamma))
    assert np.array_equal(pred, rbf.predict(X_te)), "for new rows pass K(new, train) (shape n_new x n_train) to the precomputed SVC."
