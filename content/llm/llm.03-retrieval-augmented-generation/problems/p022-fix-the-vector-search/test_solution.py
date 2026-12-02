import numpy as np

from solution import search

V = np.array([[1.0, 0.0], [0.6, 0.8], [0.0, 1.0], [-1.0, 0.0]])


def test_bug_the_best_match_must_come_first():
    out = search(V, np.array([1.0, 0.0]), k=2)
    assert [i for i, _ in out] == [0, 1], f"got {[i for i, _ in out]}: argsort sorts ascending, so the WORST matches came first. Sort by -similarity."


def test_bug_long_vectors_must_not_win_by_length():
    vectors = np.array([[1.0, 0.0], [8.0, 6.0], [0.0, 1.0]])
    out = search(vectors, np.array([1.0, 0.0]), k=1)
    assert out[0][0] == 0, "a raw dot product lets a long vector ([8, 6], a long chunk) win: normalise to compare directions (cosine)."
    assert abs(out[0][1] - 1.0) < 1e-12, "The score of a vector that points exactly at the query must be the cosine 1.0, not a raw dot product."


def test_bug_the_filter_must_come_before_top_k():
    allowed = np.array([False, False, True, True])
    out = search(V, np.array([1.0, 0.0]), k=2, allowed=allowed)
    assert [i for i, _ in out] == [2, 3], f"two vectors are allowed and k = 2: return both. Filtering after taking the top k returned {out}."


def test_never_returns_a_filtered_out_vector_and_handles_zero_rows():
    allowed = np.array([False, True, False, False])
    assert [i for i, _ in search(V, np.array([1.0, 0.0]), k=3, allowed=allowed)] == [1], "Only vector 1 is allowed, so only index 1 may be returned: never return a filtered-out vector."
    out = search(np.array([[0.0, 0.0], [1.0, 0.0]]), np.array([1.0, 0.0]), k=2)
    assert [i for i, _ in out] == [1, 0] and not np.isnan([s for _, s in out]).any(), "A zero row must be handled without nan: give it similarity 0, so it ranks after [1, 0]."
