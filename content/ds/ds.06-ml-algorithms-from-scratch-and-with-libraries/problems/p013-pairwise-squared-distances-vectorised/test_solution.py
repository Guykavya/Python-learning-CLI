import time

import numpy as np
from scipy.spatial.distance import cdist

from solution import pairwise_sq_dist


def test_tiny():
    out = pairwise_sq_dist(np.array([[0.0, 0.0], [3.0, 4.0]]), np.array([[0.0, 0.0]]))
    assert out.shape == (2, 1), "one row per row of A, one column per row of B."
    assert np.allclose(out, [[0.0], [25.0]]), "squared distance from (3, 4) to (0, 0) is 25 (not 5: no square root)."


def test_matches_cdist():
    r = np.random.default_rng(0)
    A, B = r.normal(size=(40, 6)) * 10, r.normal(size=(25, 6))
    assert np.allclose(pairwise_sq_dist(A, B), cdist(A, B) ** 2, rtol=1e-9, atol=1e-8), "must equal cdist(A, B) ** 2: square each coordinate difference BEFORE summing."


def test_never_negative():
    r = np.random.default_rng(1)
    A = r.normal(size=(200, 3)) * 1e4
    out = pairwise_sq_dist(A, A)
    assert np.all(out >= 0), "rounding gives tiny negatives on the diagonal: clip at 0 with np.maximum(d2, 0)."
    assert np.all(np.isfinite(np.sqrt(out))), "a square root of the result must never give NaN."


def test_fast():
    r = np.random.default_rng(2)
    A, B = r.random((1000, 10)), r.random((1000, 10))
    t0 = time.perf_counter()
    pairwise_sq_dist(A, B)
    took = time.perf_counter() - t0
    assert took < 1.0, f"1,000 x 1,000 took {took:.2f} s: use the matrix-product identity, no Python loops."
