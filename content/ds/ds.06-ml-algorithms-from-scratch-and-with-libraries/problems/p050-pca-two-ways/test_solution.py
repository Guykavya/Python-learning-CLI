import numpy as np
import pytest
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

from solution import PCAScratch, eigen_variances

def regression_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d)) * r.uniform(0.1, 10, d) + r.uniform(-5, 5, d)
    return X, X @ r.normal(size=d) + r.normal() + r.normal(0, 0.5, n)


def classification_data(seed, n=300, d=4):
    r = np.random.default_rng(seed)
    X = r.normal(size=(n, d))
    return X, (r.random(n) < 1 / (1 + np.exp(-(X @ r.normal(size=d))))).astype(int)


def test_example():
    X = np.array([[2.0, 0.0], [0.0, 0.0], [-2.0, 0.0], [0.0, 1.0], [0.0, -1.0]])
    p = PCAScratch(2).fit(X)
    assert np.allclose(p.components_, [[1, 0], [0, 1]]), "the first axis is the long one; flip signs so the largest entry is positive."
    assert np.allclose(p.explained_variance_, [2.0, 0.5]), "variances are S**2 / (n - 1) of the CENTRED data."
    assert np.allclose(p.explained_variance_ratio_, [0.8, 0.2]), "explained_variance_ratio_ = variance / total variance: [0.8, 0.2] here."


def test_digits():
    X = load_digits().data
    ours = PCAScratch(10).fit(X)
    sk = PCA(n_components=10, svd_solver="full").fit(X)
    assert ours.components_.shape == (10, 64), "components_ has one row per component and one column per feature: shape (10, 64)."
    assert np.allclose(ours.explained_variance_, sk.explained_variance_, rtol=1e-10), "variances differ: centre X, then S**2 / (n - 1)."
    assert np.allclose(ours.explained_variance_ratio_, sk.explained_variance_ratio_, rtol=1e-10), "the ratio divides by the total variance of ALL components, not just the first k."
    assert np.allclose(ours.components_, sk.components_, atol=1e-9), "components differ: apply the sign rule (largest |entry| of each component positive)."
    assert np.allclose(ours.transform(X[:50]), sk.transform(X[:50]), atol=1e-8), "transform = (X - mean_) @ components_.T."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_random_data_and_eigen_route(seed):
    X, _ = regression_data(seed, d=6)
    ours = PCAScratch(3).fit(X)
    sk = PCA(3, svd_solver="full").fit(X)
    assert np.allclose(ours.components_, sk.components_, atol=1e-9), "components differ on random data: centre X, use SVD and apply the sign rule."
    assert np.allclose(eigen_variances(X, 3), sk.explained_variance_, rtol=1e-9), "the covariance eigenvalues (np.cov uses n - 1), sorted largest first, are the same variances."
