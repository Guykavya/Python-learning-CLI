import numpy as np
import pytest
from sklearn.datasets import make_blobs

from solution import kmeans_pp

TRUE = np.array([[0.0, 0.0], [10.0, 0.0], [0.0, 10.0], [10.0, 10.0]])


def test_forced_case():
    X = np.array([[0.0, 0.0], [0.0, 0.0], [0.0, 0.0], [10.0, 0.0]])
    for seed in range(20):
        C = kmeans_pp(X, 2, seed)
        assert C.shape == (2, 2), "kmeans_pp must return k centres of dimension d: shape (2, 2)."
        assert {tuple(c) for c in C} == {(0.0, 0.0), (10.0, 0.0)}, "a point at squared distance 0 from a chosen centre must have probability 0."


def test_centres_are_data_points_and_seeded():
    X, _ = make_blobs(300, centers=TRUE, cluster_std=0.8, random_state=0)
    C = kmeans_pp(X, 4, seed=3)
    assert C.shape == (4, 2), "return k centres of dimension d."
    rows = {tuple(x) for x in X}
    assert all(tuple(c) in rows for c in C), "every centre must be a data point."
    assert np.array_equal(C, kmeans_pp(X, 4, seed=3)), "same seed, same centres: use one np.random.default_rng(seed)."
    assert not np.array_equal(C, kmeans_pp(X, 4, seed=4)), "a different seed must give different centres: is the seed really used?"


def test_spreads_over_the_blobs():
    X, _ = make_blobs(300, centers=TRUE, cluster_std=0.8, random_state=0)
    hits = 0
    for seed in range(50):
        C = kmeans_pp(X, 4, seed)
        nearest_blob = np.argmin(((C[:, None, :] - TRUE[None]) ** 2).sum(2), axis=1)
        hits += len(set(nearest_blob.tolist())) == 4
    assert hits >= 45, f"only {hits}/50 starts put one centre in every blob: choose with probability proportional to the SQUARED distance."
