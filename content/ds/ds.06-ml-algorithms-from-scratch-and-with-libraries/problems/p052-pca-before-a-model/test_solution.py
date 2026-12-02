import numpy as np
import pytest
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.model_selection import cross_val_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from solution import pca_pipeline


class SpyPCA(PCA):
    fitted_rows = []                                  # class-level: survives sklearn's clone()

    def fit(self, X, y=None):
        SpyPCA.fitted_rows.append(len(X))
        return super().fit(X, y)

    def fit_transform(self, X, y=None):
        SpyPCA.fitted_rows.append(len(X))
        return super().fit_transform(X, y)


@pytest.fixture(scope="module")
def digits():
    d = load_digits()
    return d.data, d.target


def test_accuracy_close_to_no_pca(digits):
    X, y = digits
    with_pca = cross_val_score(pca_pipeline(20), X, y, cv=5).mean()
    without = cross_val_score(make_pipeline(StandardScaler(), KNeighborsClassifier(5)), X, y, cv=5).mean()
    assert with_pca >= without - 0.02, f"with PCA {with_pca:.3f} vs without {without:.3f}: scaler -> PCA(k) -> KNeighborsClassifier(5)."


def test_pca_fitted_inside_the_folds(digits):
    X, y = digits
    SpyPCA.fitted_rows.clear()
    pipe = pca_pipeline(20, pca_cls=SpyPCA)
    assert not hasattr(pipe, "classes_"), "return an unfitted pipeline."
    cross_val_score(pipe, X, y, cv=5)
    assert len(SpyPCA.fitted_rows) == 5, "use pca_cls(n_components=k) as a pipeline step: it is then fitted once per fold."
    assert max(SpyPCA.fitted_rows) < len(X), "the PCA saw all rows: it must be fitted only on each fold's training rows."


def test_keeps_k_components(digits):
    X, y = digits
    pipe = pca_pipeline(12).fit(X, y)
    names = [type(s).__name__ for s in pipe.named_steps.values()]
    assert names == ["StandardScaler", "PCA", "KNeighborsClassifier"], "the steps, in order: scale, reduce, classify."
    assert list(pipe.named_steps.values())[1].n_components_ == 12, "pass k as n_components."
