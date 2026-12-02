import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer, load_iris
from sklearn.naive_bayes import GaussianNB

from solution import GaussianNBScratch


def test_tiny_example():
    X, y = np.array([[0.0], [2.0], [10.0], [12.0]]), np.array([0, 0, 1, 1])
    m = GaussianNBScratch().fit(X, y)
    assert np.allclose(m.theta_, [[1.0], [11.0]]), "theta_ = per-class means."
    assert np.allclose(m.var_, [[1.0 + 26e-9], [1.0 + 26e-9]], rtol=0, atol=1e-15), "var_ = per-class variance with ddof=0 (here 1.0), plus var_smoothing * max overall column variance (1e-9 * 26)."
    assert np.allclose(m.class_prior_, [0.5, 0.5]), "class_prior_ is the share of rows of each class: 0.5 and 0.5 here."
    assert m.predict(np.array([[3.0]]))[0] == 0, "a point at 3.0 is much closer to the class 0 mean (1.0) than to class 1 (11.0): predict 0."


@pytest.mark.parametrize("loader", [load_breast_cancer, load_iris])
@pytest.mark.parametrize("vs", [1e-9, 1e-3])
def test_matches_sklearn(loader, vs):
    X, y = loader(return_X_y=True)
    ours = GaussianNBScratch(var_smoothing=vs).fit(X, y)
    sk = GaussianNB(var_smoothing=vs).fit(X, y)
    assert np.allclose(ours.theta_, sk.theta_, rtol=0, atol=1e-9), "class means differ."
    assert np.allclose(ours.var_, sk.var_, rtol=1e-12, atol=1e-12), "variances differ: ddof=0, and add var_smoothing * (largest column variance over ALL rows)."
    assert np.allclose(ours.class_prior_, sk.class_prior_), "class_prior_ differs: it is the share of rows in each class."
    assert np.allclose(ours.predict_proba(X), sk.predict_proba(X), rtol=0, atol=1e-9), "probabilities differ: log prior - 0.5*sum log(2 pi var) - 0.5*sum (x - theta)^2 / var, normalised with logsumexp."
    assert np.array_equal(ours.predict(X), sk.predict(X)), "predicted labels differ from scikit-learn: check the log-probabilities and take the argmax over classes."


def test_no_underflow():
    X, y = load_breast_cancer(return_X_y=True)
    m = GaussianNBScratch().fit(X, y)
    P = m.predict_proba(X * 3)
    assert np.all(np.isfinite(P)) and np.allclose(P.sum(1), 1.0), "far-away rows give joint log-likelihoods around -1e5: exp() of them is 0 and 0/0 = nan. Normalise in log space with logsumexp."


def test_string_labels():
    X = np.array([[0.0], [0.5], [5.0], [5.5]])
    m = GaussianNBScratch().fit(X, np.array(["no", "no", "yes", "yes"]))
    assert list(m.predict(np.array([[0.2], [5.2]]))) == ["no", "yes"], "predict returns labels from classes_."
