import warnings

import numpy as np

from solution import softmax


def test_hand_value_1d():
    got = softmax(np.array([0.0, np.log(3.0)]))
    assert np.shape(got) == (2,), f"a 1-D input gives a 1-D output of the same length, got shape {np.shape(got)}."
    assert np.allclose(got, [0.25, 0.75], atol=1e-12), f"softmax([0, ln 3]) = [1, 3] / 4 = [0.25, 0.75], got {got}."


def test_large_scores_give_no_nan():
    with warnings.catch_warnings():
        warnings.simplefilter("error")                     # an overflow warning becomes an error
        try:
            got = softmax(np.array([1000.0, 1001.0]))
        except RuntimeWarning:
            raise AssertionError("exp(1000) overflowed: subtract the maximum score before calling np.exp.") from None
    assert np.all(np.isfinite(got)), f"got {got}: subtract the maximum before exp, so the largest exponent is 0."
    e = np.exp(1.0)
    assert np.allclose(got, [1 / (1 + e), e / (1 + e)], atol=1e-12), f"softmax([1000, 1001]) = softmax([0, 1]) = [0.2689, 0.7311], got {got}."


def test_rows_of_a_2d_input():
    z = np.array([[1.0, 2.0, 3.0], [1000.0, 1001.0, 1002.0], [-5.0, 0.0, 5.0]])
    got = softmax(z)
    assert np.shape(got) == (3, 3), f"output shape must equal the input shape (3, 3), got {np.shape(got)}."
    assert np.all(np.isfinite(got)), "a 2-D input gave nan: subtract each ROW's maximum (axis=-1, keepdims=True)."
    sums = np.sum(got, axis=1)
    assert np.allclose(sums, 1.0, atol=1e-12), (
        f"each ROW must sum to 1, row sums are {sums}. Did you sum over axis=0 (the columns) or over the whole array?")
    assert np.allclose(got[0], got[1], atol=1e-12), "rows [1, 2, 3] and [1000, 1001, 1002] differ only by a constant, so their softmax is equal."


def test_rows_with_very_different_scales():
    z = np.array([[1000.0, 1001.0], [0.0, 1.0]])
    got = softmax(z)
    assert np.all(np.isfinite(got)), (
        "the row [0, 1] gave nan: you subtracted the maximum of the WHOLE array (1001), so exp(-1001) underflows to 0 "
        "and you divide 0 by 0. Subtract each row's own maximum.")
    assert np.allclose(got[0], got[1], atol=1e-12), "both rows are [0, 1] up to a shift, so both give [0.2689, 0.7311]."


def test_shift_invariance():
    r = np.random.default_rng(0)
    z = r.normal(size=(5, 4))
    shifts = r.normal(0, 50, size=(5, 1))                  # a different constant added to each row
    assert np.allclose(softmax(z), softmax(z + shifts), atol=1e-12), "adding a constant to a row must not change that row's softmax."


def test_input_not_changed():
    z = np.array([[3.0, 1.0], [2.0, 5.0]]); z0 = z.copy()
    softmax(z)
    assert np.array_equal(z, z0), "softmax changed its input: z -= z.max(...) works IN PLACE. Use z - z.max(...) to make a new array."
