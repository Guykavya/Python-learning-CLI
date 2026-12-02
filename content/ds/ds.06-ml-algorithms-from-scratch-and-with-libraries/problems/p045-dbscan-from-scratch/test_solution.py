import numpy as np
import pytest
from sklearn.cluster import DBSCAN
from sklearn.datasets import make_blobs, make_moons
from sklearn.metrics import adjusted_rand_score

from solution import dbscan_scratch


def test_example():
    labels, core = dbscan_scratch(np.array([[0.0], [1.0], [2.0], [10.0]]), 1.1, 3)
    assert list(core) == [False, True, False, False], "a core point has at least min_samples points within eps, ITSELF INCLUDED."
    assert list(labels) == [0, 0, 0, -1], "0 and 2 are border points of 1's cluster; 10 is noise (-1)."


def noisy_blobs(seed):
    X, _ = make_blobs(250, centers=[[0, 0], [4, 0], [2, 4]], cluster_std=0.6, random_state=seed)
    noise = np.random.default_rng(seed).uniform(-3, 7, (30, 2))
    return np.vstack([X, noise])


@pytest.mark.parametrize("name,eps,ms", [("moons", 0.2, 5), ("moons", 0.12, 4), ("blobs", 0.5, 5), ("blobs", 0.35, 6)])
@pytest.mark.parametrize("seed", [0, 1])
def test_matches_sklearn(name, eps, ms, seed):
    X = make_moons(300, noise=0.07, random_state=seed)[0] if name == "moons" else noisy_blobs(seed)
    labels, core = dbscan_scratch(X, eps, ms)
    sk = DBSCAN(eps=eps, min_samples=ms).fit(X)
    assert np.array_equal(np.flatnonzero(core), sk.core_sample_indices_), "core points differ: count neighbours with distance <= eps, the point itself included."
    assert np.array_equal(labels == -1, sk.labels_ == -1), "noise points differ: a non-core point within eps of ANY core point is a border point, not noise."
    assert adjusted_rand_score(labels, sk.labels_) == 1.0, "the clusters differ: grow each cluster from an unlabelled core point with a stack, visiting points by index."
