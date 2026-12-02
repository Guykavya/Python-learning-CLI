import numpy as np
import pytest
from sklearn.ensemble import GradientBoostingClassifier

from solution import BoostClassifierScratch

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_on_training_rows(seed):
    X, y = classification_data(seed, n=400)
    X_tr, y_tr, X_te, y_te = X[:300], y[:300], X[300:], y[300:]
    ours = BoostClassifierScratch(50, 0.1, 3, 5).fit(X_tr, y_tr)
    sk = GradientBoostingClassifier(n_estimators=50, learning_rate=0.1, max_depth=3, min_samples_leaf=5, random_state=0).fit(X_tr, y_tr)
    p0 = y_tr.mean()
    assert abs(ours.init_ - np.log(p0 / (1 - p0))) < 1e-12, "F0 = log-odds of the class-1 share."
    assert np.allclose(ours.decision_function(X_tr), sk.decision_function(X_tr), rtol=0, atol=1e-9), (
        "training log-odds differ: trees fit y - p, and each leaf value is sum(y - p) / sum(p(1 - p)) over its rows (a Newton step).")
    acc_ours = np.mean(ours.predict(X_te) == y_te)
    assert abs(acc_ours - sk.score(X_te, y_te)) <= 0.02, "test accuracy should be within 0.02 of scikit-learn's."


def test_probabilities():
    X, y = classification_data(3)
    m = BoostClassifierScratch(20, 0.1, 2, 5).fit(X, y)
    P = m.predict_proba(X)
    assert P.shape == (len(X), 2) and np.allclose(P.sum(1), 1.0), "two columns, P(class 0) and P(class 1), summing to 1."
    assert np.allclose(P[:, 1], 1 / (1 + np.exp(-m.decision_function(X)))), "P(class 1) = sigmoid(decision_function)."
    assert np.array_equal(m.predict(X), (P[:, 1] > 0.5).astype(int)), "predict must give class 1 where P(class 1) is above 0.5, else class 0."


def test_raw_residual_leaves_are_not_enough():
    X, y = classification_data(4)
    sk = GradientBoostingClassifier(n_estimators=10, learning_rate=0.5, max_depth=2, min_samples_leaf=5, random_state=0).fit(X, y)
    ours = BoostClassifierScratch(10, 0.5, 2, 5).fit(X, y)
    assert np.allclose(ours.decision_function(X), sk.decision_function(X), atol=1e-9), "with a large learning rate, keeping the tree's plain mean residual as the leaf value is far off: use the Newton step."
