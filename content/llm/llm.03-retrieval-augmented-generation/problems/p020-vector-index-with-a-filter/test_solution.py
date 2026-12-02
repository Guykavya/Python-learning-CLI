import numpy as np
import pytest

from solution import VectorIndex

V = np.array([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]])


def brute(vectors, q, k, allowed=None):
    n = lambda x: x / np.linalg.norm(x) if np.linalg.norm(x) else x
    sims = [float(n(v) @ n(q)) for v in vectors]
    idx = [i for i in range(len(vectors)) if allowed is None or allowed[i]]
    return sorted(idx, key=lambda i: (-sims[i], i))[:k]


def test_the_example():
    out = VectorIndex(V).search(np.array([1.0, 0.2]), k=2)
    assert [i for i, _ in out] == [0, 2] and out[0][1] == pytest.approx(1 / np.sqrt(1.04)), "normalise the stored vectors and the query: a cosine, not a raw dot product."
    assert isinstance(out[0][0], int) and isinstance(out[0][1], float), "Results must be (int index, float score) pairs: convert numpy values with int() and float()."


def test_the_filter_is_applied_before_top_k():
    out = VectorIndex(V).search(np.array([1.0, 0.2]), k=2, allowed=np.array([False, True, True]))
    assert [i for i, _ in out] == [2, 1], "the best allowed vectors, still k of them."
    assert VectorIndex(V).search(np.array([1.0, 0.2]), k=5, allowed=np.array([False, False, True])) == [(2, pytest.approx(1.2 / np.sqrt(2) / np.sqrt(1.04)))], \
        "only one vector is allowed: return one, never a filtered-out one."


def test_long_vectors_do_not_win_by_length():
    vectors = np.array([[10.0, 10.0], [1.0, 0.0]])
    assert VectorIndex(vectors).search(np.array([1.0, 0.0]), k=1)[0][0] == 1, "cosine ignores length: [1, 0] points exactly at the query."


def test_ties_break_by_lower_index():
    vectors = np.array([[0.0, 1.0], [1.0, 0.0], [2.0, 0.0], [3.0, 0.0]])
    assert [i for i, _ in VectorIndex(vectors).search(np.array([1.0, 0.0]), k=3)] == [1, 2, 3], "Equal scores must be ordered by the lower index first (use a stable sort, not an unstable top-k)."


def test_against_brute_force():
    rng = np.random.default_rng(1)
    vecs = rng.normal(size=(40, 6))
    idx = VectorIndex(vecs)
    for _ in range(20):
        q = rng.normal(size=6)
        allowed = rng.random(40) < 0.5
        assert [i for i, _ in idx.search(q, 5)] == brute(vecs, q, 5), "Without a filter the top 5 must match brute-force cosine search: normalise stored vectors and the query."
        assert [i for i, _ in idx.search(q, 5, allowed)] == brute(vecs, q, 5, allowed), "With a filter, apply 'allowed' before taking the top k so the best allowed vectors are returned."
