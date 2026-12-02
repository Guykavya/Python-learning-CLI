import numpy as np
import pytest
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs

from solution import kmeans_lloyd


def test_example():
    X = np.array([[0.0], [1.0], [10.0], [11.0]])
    init = np.array([[0.0], [1.0]])
    labels, C, inertia, n_iter = kmeans_lloyd(X, init)
    assert list(labels) == [0, 0, 1, 1], "after convergence 0 and 1 share a centre, 10 and 11 the other."
    assert np.allclose(C, [[0.5], [10.5]]) and abs(inertia - 1.0) < 1e-12, "centres are the means of their points; inertia = sum of squared distances to them."
    assert n_iter == 3, "two iterations move the centres, the third finds no change and stops."
    assert np.array_equal(init, [[0.0], [1.0]]), "do not modify init_centres in place: work on a copy."


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_matches_sklearn(seed):
    X, _ = make_blobs(n_samples=400, centers=5, cluster_std=1.5, random_state=seed)
    init = X[:5].copy()
    labels, C, inertia, _ = kmeans_lloyd(X, init)
    km = KMeans(n_clusters=5, init=init, n_init=1, algorithm="lloyd", tol=0, max_iter=300).fit(X)
    assert np.array_equal(labels, km.labels_), "labels differ from the same start: assign to the NEAREST centre, then move each centre to the mean."
    assert np.allclose(C, km.cluster_centers_, rtol=0, atol=1e-9), "centres differ: stop only when the centres no longer change."
    assert np.isclose(inertia, km.inertia_, rtol=1e-10), "inertia = sum of squared distances from each point to its own centre."


def test_max_iter_caps():
    X, _ = make_blobs(n_samples=300, centers=4, cluster_std=2.0, random_state=7)
    _, _, _, n = kmeans_lloyd(X, X[:4], max_iter=2)
    assert n == 2, "max_iter caps the number of iterations."
