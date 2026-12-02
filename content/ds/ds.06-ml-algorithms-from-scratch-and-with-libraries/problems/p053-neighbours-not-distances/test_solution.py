import numpy as np
import pytest
from sklearn.manifold import TSNE

from solution import gap_ratio, knn_indices, neighbour_preservation

def three_clusters(n_per=100, seed=0):
    """Chapter 12.3: A tight (spread 0.5) and B loose (spread 3) are close; C is ten times further away."""
    r = np.random.default_rng(seed)
    dim = 10
    centre = {"A": np.zeros(dim), "B": np.r_[5.0, np.zeros(dim - 1)], "C": np.r_[50.0, np.zeros(dim - 1)]}
    spread = {"A": 0.5, "B": 3.0, "C": 1.0}
    X = np.vstack([centre[g] + r.normal(0, spread[g], (n_per, dim)) for g in "ABC"])
    return X, np.repeat(list("ABC"), n_per)


@pytest.fixture(scope="module")
def embedded():
    X, g = three_clusters()
    Y = TSNE(n_components=2, perplexity=30, max_iter=500, init="pca", random_state=0).fit_transform(X)
    return X, Y, g


def test_knn_indices_small():
    Z = np.array([[0.0], [1.0], [3.0], [10.0]])
    nb = knn_indices(Z, 2)
    assert nb.shape == (4, 2), "knn_indices must return k neighbour indices for each of the 4 points: shape (4, 2)."
    assert [set(r) for r in nb.tolist()] == [{1, 2}, {0, 2}, {1, 0}, {2, 1}], "the k nearest OTHER points (a point is not its own neighbour)."


def test_preservation_extremes():
    X, g = three_clusters(30)
    assert neighbour_preservation(X, X, 5) == 1.0, "an embedding identical to the data keeps every neighbour."
    assert neighbour_preservation(X, 3 * X + 7, 5) == 1.0, "scaling and shifting keep every neighbour."


def test_tsne_keeps_neighbours_not_gaps(embedded):
    X, Y, g = embedded
    Y_random = np.random.default_rng(0).normal(size=(len(X), 2))
    kept = neighbour_preservation(X, Y, 10)
    kept_random = neighbour_preservation(X, Y_random, 10)
    assert kept > 0.3 and kept > 5 * kept_random, f"t-SNE kept {kept:.2f} of the neighbours, a random layout {kept_random:.2f}."
    true_ratio = gap_ratio(X, g)
    assert abs(true_ratio - 0.10) < 0.01, "in the original 10-D data A-B is a tenth of A-C (centroid distances)."
    assert abs(gap_ratio(Y, g) - true_ratio) > 0.05, "the t-SNE gap ratio is NOT the true one: distances between clusters are not preserved."
