import numpy as np
import pandas as pd
import pytest
from sklearn import cluster, decomposition, linear_model, naive_bayes
from sklearn.base import BaseEstimator, clone
from sklearn.datasets import make_blobs

import solution as sm

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)

SEEDS = [0, 1, 2]


@pytest.mark.parametrize("seed", SEEDS)
def test_linear_regression_gd(seed):
    X, y = regression_data(seed)
    ours, sk = sm.LinearRegressionGD().fit(X, y), linear_model.LinearRegression().fit(X, y)
    assert np.allclose(ours.coef_, sk.coef_, atol=1e-6), "weights differ: check the back-conversion from standardised units (divide by the std)."
    assert np.isclose(ours.intercept_, sk.intercept_, atol=1e-6), "intercept differs: it must absorb sum(w_z * mean / std)."


@pytest.mark.parametrize("seed", SEEDS)
@pytest.mark.parametrize("C", [0.01, 1.0, 100.0])
def test_logistic_regression_newton(seed, C):
    X, y = classification_data(seed)
    ours = sm.LogisticRegressionNewton(C=C).fit(X, y)
    sk = linear_model.LogisticRegression(C=C, tol=1e-12, max_iter=10000).fit(X, y)
    assert np.allclose(ours.coef_, sk.coef_, atol=1e-6), "weights differ: is C multiplying the loss (not the penalty), and is the intercept unpenalised?"
    assert np.allclose(ours.predict_proba(X), sk.predict_proba(X), atol=1e-7), "predict_proba differs from scikit-learn: [1 - p, p] with p from the fitted weights."


@pytest.mark.parametrize("seed", SEEDS)
def test_gaussian_nb(seed):
    X, y = classification_data(seed)
    ours, sk = sm.GaussianNB().fit(X, y), naive_bayes.GaussianNB().fit(X, y)
    assert np.allclose(ours.var_, sk.var_, rtol=0, atol=1e-12), "variances differ: use ddof=0 and add var_smoothing * max variance."
    assert np.allclose(ours.predict_proba(X), sk.predict_proba(X), atol=1e-9), "predict_proba differs from scikit-learn: normalise the joint log-likelihood with logsumexp."


@pytest.mark.parametrize("seed", SEEDS)
def test_kmeans_same_start(seed):
    X, _ = make_blobs(n_samples=400, centers=5, cluster_std=1.5, random_state=seed)
    init = X[:5].copy()
    ours = sm.KMeans(5, init=init).fit(X)
    sk = cluster.KMeans(5, init=init, n_init=1, algorithm="lloyd", tol=0).fit(X)
    assert np.array_equal(ours.labels_, sk.labels_), "labels differ from the same start: check the assign/update order and the stopping rule."
    assert np.allclose(ours.cluster_centers_, sk.cluster_centers_, atol=1e-9), "cluster_centers_ differ from the same start: each centre is the mean of its assigned points."
    assert np.isclose(ours.inertia_, sk.inertia_, rtol=1e-10), "inertia_ differs: sum of squared distances of every point to its centre."


@pytest.mark.parametrize("seed", SEEDS)
def test_pca(seed):
    X, _ = regression_data(seed, d=6)
    ours, sk = sm.PCA(3).fit(X), decomposition.PCA(3, svd_solver="full").fit(X)
    assert np.allclose(ours.explained_variance_, sk.explained_variance_, rtol=1e-10), "variances differ: divide S**2 by n - 1, not n."
    assert np.allclose(ours.components_, sk.components_, atol=1e-9), "components differ: apply the sign rule (largest entry positive)."
    assert np.allclose(ours.transform(X), sk.transform(X), atol=1e-8), "transform differs: (X - mean_) @ components_.T."


def test_all_are_estimators():
    for cls in [sm.LinearRegressionGD, sm.LogisticRegressionNewton, sm.GaussianNB, sm.KMeans, sm.PCA]:
        obj = cls()
        assert isinstance(obj, BaseEstimator), f"{cls.__name__} should inherit BaseEstimator (after its mixin)."
        c = clone(obj)
        assert c.get_params() == obj.get_params(), f"{cls.__name__}: __init__ must store its arguments unchanged."


@pytest.fixture(scope="module")
def report():
    return sm.comparison_report(seed=0)


def test_report_shape(report):
    assert isinstance(report, pd.DataFrame), "the report must be a pandas DataFrame."
    assert list(report.columns) == ["model", "metric", "ours", "sklearn", "max_diff", "ok"], "columns: model, metric, ours, sklearn, max_diff, ok."
    assert report["model"].tolist() == ["LinearRegressionGD", "LogisticRegressionNewton", "GaussianNB", "KMeans", "PCA"], "one row per class, in the table's order."
    assert report["metric"].tolist() == ["R2", "accuracy", "accuracy", "inertia", "explained variance ratio"], "one metric per row, in this order: R2, accuracy, accuracy, inertia, explained variance ratio."


def test_report_values(report):
    Xr, yr = regression_data(0, n=500, d=5)
    Xc, yc = classification_data(0, n=500, d=5)
    Xk, _ = make_blobs(n_samples=500, centers=4, random_state=0)
    expected_sk = [
        linear_model.LinearRegression().fit(Xr, yr).score(Xr, yr),
        linear_model.LogisticRegression(C=1.0, tol=1e-12, max_iter=10000).fit(Xc, yc).score(Xc, yc),
        naive_bayes.GaussianNB().fit(Xc, yc).score(Xc, yc),
        cluster.KMeans(4, init=Xk[:4].copy(), n_init=1, algorithm="lloyd", tol=0).fit(Xk).inertia_,
        decomposition.PCA(3, svd_solver="full").fit(Xr).explained_variance_ratio_.sum(),
    ]
    assert np.allclose(report["sklearn"].astype(float), expected_sk, rtol=1e-9), "the sklearn column must be computed on the data described in the table (seed, n=500, d=5)."
    assert np.allclose(report["ours"].astype(float), report["sklearn"].astype(float), rtol=1e-6), "ours and sklearn metrics should agree."
    assert (report["max_diff"].astype(float) <= 1e-6).all() and report["ok"].astype(bool).all(), "every model should match: max_diff <= 1e-6 and ok True."
    assert sm.comparison_report(seed=1)["sklearn"].iloc[0] != report["sklearn"].iloc[0], "the seed must change the data."
