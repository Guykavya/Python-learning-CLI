import numpy as np
import pytest
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA

from solution import components_for_variance, reconstruction_rmse


@pytest.fixture(scope="module")
def X():
    return load_digits().data


@pytest.mark.parametrize("threshold", [0.5, 0.9, 0.95, 0.99])
def test_components_for_variance(X, threshold):
    k = components_for_variance(X, threshold)
    assert k == PCA(threshold, svd_solver="full").fit(X).n_components_, "smallest k whose cumulative explained variance ratio reaches the threshold."
    cum = np.cumsum(PCA(svd_solver="full").fit(X).explained_variance_ratio_)
    assert cum[k - 1] >= threshold and (k == 1 or cum[k - 2] < threshold), "k must be the smallest count whose cumulative ratio reaches the threshold: cum[k-1] >= threshold and cum[k-2] < threshold."


def test_95_percent_needs_29(X):
    assert components_for_variance(X, 0.95) == 29, "the chapter found 29 components for 95% of the variance."


def test_error_falls_with_k(X):
    errs = [reconstruction_rmse(X, k) for k in [2, 10, 20, 40, 64]]
    assert all(a > b for a, b in zip(errs, errs[1:-1])), f"the reconstruction error must fall as k grows: {np.round(errs, 3)}"
    assert abs(errs[0] - 3.663) < 0.01 and abs(errs[2] - 1.409) < 0.01, "RMS over ALL pixels of X - inverse_transform(transform(X)): 3.66 for k = 2, 1.41 for k = 20."
    assert errs[-1] < 1e-10, "keeping all 64 components reconstructs the data exactly."
