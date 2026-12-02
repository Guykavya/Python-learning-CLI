import numpy as np

from solution import encode


def test_example():
    a, b, cats = encode(["Pune", "Delhi", "Pune"], ["Delhi", "Goa"])
    assert list(cats) == ["Delhi", "Pune"], "categories come back sorted, as the encoder stores them."
    np.testing.assert_array_equal(np.asarray(a), [[0, 1], [1, 0], [0, 1]], err_msg="training matrix: one 1 per row, in the column of its category.")
    np.testing.assert_array_equal(np.asarray(b), [[1, 0], [0, 0]], err_msg="the unseen city 'Goa' must become a row of zeros, not an error.")


def test_unknown_gives_zero_row_not_error(cars):
    cities = cars["city"].tolist()
    a, b, cats = encode(cities[:600], cities[600:700] + ["Atlantis"])
    b = np.asarray(b)
    assert b.shape == (101, len(cats)), "one row per test value, one column per training category."
    assert b[-1].sum() == 0, "'Atlantis' was never seen: all zeros."
    assert (b[:-1].sum(axis=1) == 1).all(), "each known city has exactly one 1."


def test_categories_learned_from_training_only():
    a, b, cats = encode(["x", "y"], ["z", "z"])
    assert list(cats) == ["x", "y"], "a category that only appears in the test data must not become a column."
    assert np.asarray(b).sum() == 0, "an unknown category in the test data must become a row of all zeros (handle_unknown='ignore'), not an error or a new column."
