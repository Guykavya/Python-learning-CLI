import numpy as np
import pytest
from sklearn.datasets import load_breast_cancer, load_iris
from sklearn.exceptions import NotFittedError
from sklearn.model_selection import GridSearchCV
from sklearn.naive_bayes import GaussianNB as SkGaussianNB

from solution import GaussianNB


@pytest.mark.parametrize("loader", [load_iris, load_breast_cancer])
def test_matches_sklearn(loader):
    X, y = loader(return_X_y=True)
    ours, sk = GaussianNB().fit(X, y), SkGaussianNB().fit(X, y)
    assert np.allclose(ours.theta_, sk.theta_, atol=1e-9) and np.allclose(ours.var_, sk.var_, rtol=1e-12, atol=1e-12), "means and smoothed variances (ddof=0) must match."
    assert np.allclose(ours.class_prior_, sk.class_prior_), "class_prior_ differs: it is the share of rows in each class."
    assert ours.n_features_in_ == X.shape[1], "remember the number of columns seen in fit."
    assert np.allclose(ours.predict_proba(X), sk.predict_proba(X), atol=1e-9), "predict_proba differs from scikit-learn: normalise the joint log-likelihood with logsumexp."
    assert np.array_equal(ours.predict(X), sk.predict(X)), "predicted labels differ from scikit-learn: take the class with the largest probability."


def test_not_fitted_error():
    with pytest.raises(NotFittedError):
        GaussianNB().predict(np.zeros((2, 3)))
    with pytest.raises(NotFittedError):
        GaussianNB().predict_proba(np.zeros((2, 3)))


def test_wrong_number_of_columns():
    X, y = load_iris(return_X_y=True)
    m = GaussianNB().fit(X, y)
    with pytest.raises(ValueError) as err:
        m.predict(X[:, :3])
    assert "3" in str(err.value) and "4" in str(err.value), "the message should name both column counts (3 given, 4 expected)."


def test_grid_search():
    X, y = load_breast_cancer(return_X_y=True)
    gs = GridSearchCV(GaussianNB(), {"var_smoothing": [1e-9, 1e-6, 1e-3]}, cv=3).fit(X, y)
    sk = GridSearchCV(SkGaussianNB(), {"var_smoothing": [1e-9, 1e-6, 1e-3]}, cv=3).fit(X, y)
    assert np.allclose(gs.cv_results_["mean_test_score"], sk.cv_results_["mean_test_score"]), "inside GridSearchCV every candidate must score like scikit-learn's GaussianNB."
