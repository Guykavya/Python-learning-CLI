import numpy as np
import pytest
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA as SkPCA

from solution import PCA


@pytest.fixture(scope="module")
def X():
    return load_digits().data


@pytest.mark.parametrize("n", [5, 20])
def test_matches_sklearn(X, n):
    ours, sk = PCA(n).fit(X), SkPCA(n, svd_solver="full").fit(X)
    assert np.allclose(ours.components_, sk.components_, atol=1e-9), "components: SVD of centred X, then the sign rule."
    assert np.allclose(ours.explained_variance_ratio_, sk.explained_variance_ratio_, rtol=1e-10), "ratio = variance / total variance of ALL components."
    Z = ours.transform(X[:40])
    assert np.allclose(Z, sk.transform(X[:40]), atol=1e-8), "transform differs: (X - mean_) @ components_.T."
    assert np.allclose(ours.inverse_transform(Z), sk.inverse_transform(Z), atol=1e-8), "inverse_transform = Z @ components_ + mean_ (do not forget the mean)."
    assert np.allclose(ours.fit_transform(X)[:40], Z, atol=1e-8), "fit_transform comes from TransformerMixin."


@pytest.mark.parametrize("share", [0.5, 0.9, 0.95])
def test_float_n_components(X, share):
    ours, sk = PCA(share).fit(X), SkPCA(share, svd_solver="full").fit(X)
    assert ours.n_components_ == sk.n_components_, "a float in (0, 1): smallest k whose cumulative ratio reaches the share (searchsorted side='right' + 1)."


@pytest.mark.parametrize("k", [3, 21, 50])
def test_round_trip_loses_the_dropped_variance(X, k):
    p = PCA(k).fit(X)
    err = ((X - p.inverse_transform(p.transform(X))) ** 2).sum() / (len(X) - 1)
    dropped = p.all_variances_[k:].sum()
    assert np.isclose(err, dropped, rtol=1e-8), f"squared reconstruction error / (n - 1) = {err:.4f} must equal the dropped variance {dropped:.4f}."
    assert len(p.all_variances_) == 64, "all_variances_ holds the variances of every component, not only the kept ones."
