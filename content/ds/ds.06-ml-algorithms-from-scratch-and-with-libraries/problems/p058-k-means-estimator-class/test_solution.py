import numpy as np
import pytest
from sklearn.cluster import KMeans as SkKMeans
from sklearn.datasets import make_blobs

from solution import KMeans


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_same_start_matches(seed):
    X, _ = make_blobs(n_samples=400, centers=5, cluster_std=1.5, random_state=seed)
    init = X[:5].copy()
    ours = KMeans(5, init=init).fit(X)
    sk = SkKMeans(5, init=init, n_init=1, algorithm="lloyd", tol=0).fit(X)
    assert np.array_equal(ours.labels_, sk.labels_), "from the same start Lloyd's algorithm is deterministic: identical labels."
    assert np.allclose(ours.cluster_centers_, sk.cluster_centers_, atol=1e-9), "cluster_centers_ differ from the same start: each centre is the mean of its assigned points."
    assert np.isclose(ours.inertia_, sk.inertia_, rtol=1e-10), "inertia_ is the sum of squared distances of every point to its centre."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_restarts_reach_sklearns_best(seed):
    X, _ = make_blobs(500, centers=5, cluster_std=1.5, random_state=seed)
    ours = KMeans(5, n_init=10, seed=0).fit(X)
    sk = SkKMeans(5, n_init=10, random_state=0).fit(X)
    assert ours.inertia_ <= 1.01 * sk.inertia_, f"inertia {ours.inertia_:.1f} vs scikit-learn {sk.inertia_:.1f}: keep the BEST of n_init k-means++ runs."
    assert ours.cluster_centers_.shape == (5, 2), "cluster_centers_ must have one row per cluster and one column per feature: shape (5, 2)."
    labels = ours.predict(X)
    assert np.array_equal(labels, ours.labels_), "predict on the training rows gives labels_ (nearest centre)."
    assert np.isclose(((X - ours.cluster_centers_[labels]) ** 2).sum(), ours.inertia_), "inertia_ must belong to the kept run."


def test_fit_predict_and_contract():
    X, _ = make_blobs(200, centers=3, random_state=4)
    m = KMeans(3, n_init=3, seed=1)
    assert m.get_params()["n_init"] == 3 and not hasattr(m, "labels_"), "the constructor must store n_init and must not create labels_ before fit."
    assert np.array_equal(m.fit_predict(X), m.labels_), "fit_predict (from ClusterMixin) returns labels_."
    a = KMeans(3, n_init=3, seed=1).fit(X).cluster_centers_
    assert np.array_equal(a, KMeans(3, n_init=3, seed=1).fit(X).cluster_centers_), "same seed, same result."
