import warnings

import numpy as np
import pytest

from solution import cosine, normalise


def test_rows_become_unit_length_and_zero_rows_stay_zero():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        out = normalise([[3, 4], [0, 0], [-2, 0]])
    np.testing.assert_allclose(out, [[0.6, 0.8], [0, 0], [-1, 0]], err_msg="divide each row by its length; a zero row stays zero (no nan, no warning).")
    assert not np.isnan(out).any(), "A zero row must stay zero: do not let 0/0 produce nan."


def test_a_single_vector_and_no_mutation():
    v = np.array([0.0, 5.0])
    np.testing.assert_allclose(normalise(v), [0, 1])
    m = np.array([[3.0, 4.0]])
    normalise(m)
    np.testing.assert_allclose(m, [[3.0, 4.0]], err_msg="return a new array; do not divide the caller's array in place.")


def test_cosine():
    assert cosine([1, 0], [1, 1]) == pytest.approx(2 ** -0.5), "cosine of [1,0] and [1,1] is 1/sqrt(2): divide the dot product by both lengths."
    assert cosine([2, 0], [5, 0]) == pytest.approx(1.0), "length does not matter, only direction."
    assert cosine([1, 0], [-3, 0]) == pytest.approx(-1.0) and cosine([1, 0], [0, 7]) == pytest.approx(0.0), "Opposite directions give -1 and perpendicular ones give 0: do not take absolute values or clip."
    assert cosine([0, 0], [1, 2]) == 0.0, "a zero vector has no direction: similarity 0."
    assert isinstance(cosine([1, 2], [3, 4]), float), "cosine must return a plain Python float, not an array or an int."


def test_batch_cosine_is_a_matrix_product():
    rng = np.random.default_rng(0)
    a, b = rng.normal(size=(5, 8)), rng.normal(size=(3, 8))
    sims = normalise(a) @ normalise(b).T
    for i in range(5):
        for j in range(3):
            assert sims[i, j] == pytest.approx(cosine(a[i], b[j])), "The matrix product of normalised rows must equal the cosine of each pair: check that normalise makes unit-length rows."
