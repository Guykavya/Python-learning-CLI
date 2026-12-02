import numpy as np
import pytest
from sklearn.datasets import load_iris
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from solution import softmax, softmax_fit, softmax_predict_proba


@pytest.fixture(scope="module")
def iris():
    d = load_iris()
    return StandardScaler().fit_transform(d.data), d.target


@pytest.fixture(scope="module")
def fitted(iris):
    X, y = iris
    return softmax_fit(X, y, C=1.0, lr=0.004, epochs=30000)


def test_softmax_is_stable():
    with np.errstate(over="raise", invalid="raise"):
        P = softmax(np.array([[1.0, 1.0, 1.0], [1000.0, 0.0, 0.0], [-1000.0, -1000.0, -999.0]]))
    assert np.allclose(P[0], 1 / 3), "equal scores give equal probabilities."
    assert np.allclose(P[1], [1, 0, 0]), "softmax of [1000, 0, 0] is [1, 0, 0]: subtract the row maximum before exp."
    assert np.allclose(P.sum(1), 1.0), "each row of probabilities sums to 1."


def test_matches_sklearn(iris, fitted):
    X, y = iris
    W, classes = fitted
    assert W.shape == (5, 3), "W has one row for the intercepts plus one per feature, one column per class: (d + 1, K)."
    P = softmax_predict_proba(W, X)
    sk = LogisticRegression(C=1.0, tol=1e-12, max_iter=10000).fit(X, y)
    assert np.allclose(P.sum(1), 1.0), "probabilities must sum to 1 per row."
    assert np.max(np.abs(P - sk.predict_proba(X))) < 1e-3, "probabilities differ from LogisticRegression: is the gradient C * Xt.T @ (P - Y) plus W (not the intercept row)?"
    acc = np.mean(classes[P.argmax(1)] == y)
    assert acc >= sk.score(X, y) - 0.03, "training accuracy should be as good as scikit-learn's."


def test_string_labels():
    r = np.random.default_rng(0)
    X = np.vstack([r.normal(m, 0.5, (30, 2)) for m in ([0, 0], [3, 0], [0, 3])])
    y = np.repeat(["cat", "dog", "owl"], 30)
    W, classes = softmax_fit(X, y, epochs=3000, lr=0.002)
    assert list(classes) == ["cat", "dog", "owl"], "classes = np.unique(y), so string labels work."
    pred = classes[softmax_predict_proba(W, X).argmax(1)]
    assert np.mean(pred == y) > 0.95, "three well-separated groups should be classified almost perfectly."
