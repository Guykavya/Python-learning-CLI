import numpy as np
import pytest
from sklearn.cluster import KMeans
from sklearn.datasets import make_blobs, make_moons
from sklearn.metrics import adjusted_rand_score

from solution import best_algorithm


def blobs(seed):
    return make_blobs(400, centers=[[0, 0], [6, 0], [3, 5]], cluster_std=1.0, random_state=seed)


def moons(seed):
    return make_moons(400, noise=0.06, random_state=seed)


def unequal(seed):
    r = np.random.default_rng(seed)
    X = np.vstack([r.normal([0, 0], 0.25, (60, 2)), r.normal([3.5, 0], 1.2, (340, 2))])
    return X, np.repeat([0, 1], [60, 340])


DATA = {"blobs": blobs, "moons": moons, "unequal": unequal}


@pytest.mark.parametrize("name", ["blobs", "moons", "unequal"])
@pytest.mark.parametrize("seed", [0, 1, 2])
def test_recovers_the_groups(name, seed):
    X, y = DATA[name](seed)
    model = best_algorithm(name)
    assert hasattr(model, "fit_predict"), "return a scikit-learn clusterer (it needs fit_predict)."
    ari = adjusted_rand_score(y, model.fit_predict(X))
    assert ari >= 0.9, f"{name}, seed {seed}: adjusted Rand index {ari:.3f}. Which belief about clusters does this data need (shape? density? size?)"


def test_k_means_really_fails_on_two_of_them():
    for name in ["moons", "unequal"]:
        X, y = DATA[name](0)
        ari = adjusted_rand_score(y, KMeans(2, n_init=10, random_state=0).fit_predict(X))
        assert ari < 0.6, "sanity check of the datasets: k-means should fail here."


def test_returns_a_new_object_each_time():
    a, b = best_algorithm("moons"), best_algorithm("moons")
    assert a is not b, "return a NEW unfitted model on every call (do not keep one global object)."
