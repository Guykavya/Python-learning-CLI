import numpy as np
import pytest
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_val_score

from solution import LogisticRegressionNewton

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


@pytest.mark.parametrize("C", [0.1, 1.0, 10.0])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_sklearn(C, seed):
    X, y = classification_data(seed)
    ours = LogisticRegressionNewton(C=C).fit(X, y)
    sk = LogisticRegression(C=C, tol=1e-12, max_iter=10000).fit(X, y)
    assert np.shape(ours.coef_) == (1, X.shape[1]) and np.shape(ours.intercept_) == (1,), "coef_ is (1, d) and intercept_ is (1,), like scikit-learn."
    assert np.allclose(ours.coef_, sk.coef_, atol=1e-6), "weights differ: C multiplies the loss (gradient AND Hessian); the intercept is not penalised."
    assert np.allclose(ours.intercept_, sk.intercept_, atol=1e-6), "intercept_ differs from scikit-learn: it is not penalised and must be fitted with the weights."
    assert np.allclose(ours.predict_proba(X), sk.predict_proba(X), atol=1e-7), "predict_proba is [1 - p, p] with p = sigmoid(decision_function)."
    assert ours.n_iter_ < 15, "Newton's method converges in a handful of steps."


def test_string_labels_and_cross_val():
    X, y = classification_data(3)
    labels = np.where(y == 1, "stay", "churn")
    m = LogisticRegressionNewton().fit(X, labels)
    assert list(m.classes_) == ["churn", "stay"], "classes_ = np.unique(y): the second class is the positive one."
    assert set(m.predict(X)) <= {"churn", "stay"}, "predict returns the original labels."
    sk = LogisticRegression(tol=1e-12, max_iter=10000).fit(X, labels)
    assert np.array_equal(m.predict(X), sk.predict(X)), "predicted labels differ from scikit-learn: map back to the original labels with classes_."
    scores = cross_val_score(LogisticRegressionNewton(), X, labels, cv=5)
    assert len(scores) == 5 and scores.mean() > 0.6, "the class must work inside cross_val_score (score comes from ClassifierMixin)."


def test_contract():
    m = LogisticRegressionNewton(C=3.0, max_iter=20, tol=1e-8)
    assert m.get_params() == {"C": 3.0, "max_iter": 20, "tol": 1e-8}, "get_params must return exactly the constructor arguments under the same names."
    assert not hasattr(clone(m), "coef_"), "__init__ only stores the arguments."
    X, y = classification_data(0)
    assert m.fit(X, y) is m, "fit must return self so calls can be chained."


def test_three_classes_refused():
    X, y = classification_data(1)
    with pytest.raises(ValueError):
        LogisticRegressionNewton().fit(X, y + (X[:, 0] > 1))
