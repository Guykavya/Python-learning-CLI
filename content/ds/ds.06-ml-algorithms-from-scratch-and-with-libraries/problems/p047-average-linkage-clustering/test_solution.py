import numpy as np
import pytest
from scipy.cluster.hierarchy import fcluster, linkage
from sklearn.datasets import make_blobs
from sklearn.metrics import adjusted_rand_score

from solution import agglomerative_average, cut


def test_example():
    Z = np.asarray(agglomerative_average(np.array([[0.0], [1.0], [5.0]])), dtype=float)
    assert Z.shape == (2, 4), "n points give n - 1 merges, each [a, b, height, size]."
    assert np.allclose(Z, [[0, 1, 1.0, 2], [2, 3, 4.5, 3]]), "the new cluster of row i gets id n + i; d(A u B, C) is the size-weighted mean of d(A, C) and d(B, C)."
    lab = cut(Z, 3, 2)
    assert lab[0] == lab[1] != lab[2], "undoing the last merge leaves {0, 1} and {2}."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_matches_scipy(seed):
    X, _ = make_blobs(30, centers=3, random_state=seed)
    Z = np.asarray(agglomerative_average(X), dtype=float)
    ref = linkage(X, method="average")
    assert np.allclose(Z[:, 2], ref[:, 2], rtol=0, atol=1e-9), "merge heights differ from scipy: always merge the closest pair, update with the size-weighted mean."
    assert np.array_equal(Z[:, :2].astype(int), ref[:, :2].astype(int)), "merged pairs differ: ids are 0..n-1 for points, n + i for the cluster of row i, smaller id first."
    assert np.array_equal(Z[:, 3], ref[:, 3]), "the 4th column is the size of the new cluster."
    for k in (2, 3, 5):
        assert adjusted_rand_score(cut(Z, 30, k), fcluster(ref, k, criterion="maxclust")) == 1.0, f"cut at k={k}: apply all merges except the last k - 1."
