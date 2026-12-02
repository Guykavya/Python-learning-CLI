import numpy as np
import pytest

from solution import prune_by_magnitude, sparsity


def test_the_smallest_magnitudes_are_zeroed():
    w = np.array([0.5, -0.1, 0.9, -0.3, 0.05, 0.7])
    out = prune_by_magnitude(w, 0.5)
    assert out.tolist() == [0.5, 0.0, 0.9, 0.0, 0.0, 0.7], "Half of 6 = 3 weights go: the smallest |w| are 0.05, 0.1 and 0.3. Rank by absolute value, not by signed value (-0.3 is small, not tiny)."


def test_signs_are_kept_on_the_survivors():
    out = prune_by_magnitude(np.array([-4.0, 1.0, 3.0, -2.0]), 0.5)
    assert out.tolist() == [-4.0, 0.0, 3.0, 0.0], "Survivors keep their value and sign; only the smallest |w| become 0."


def test_exact_count_and_ties_by_index():
    w = np.array([3.0, -1.0, 1.0, -1.0, 2.0, 1.0])       # |w| = 3 1 1 1 2 1: four ties for the smallest
    out = prune_by_magnitude(w, 0.5)                       # k = 3: the first three in index order among the ties
    assert out.tolist() == [3.0, 0.0, 0.0, 0.0, 2.0, 1.0], "Exactly k = int(6 * 0.5) = 3 weights are zeroed. Among equal magnitudes the lower index goes first (stable sort), so index 1, 2, 3 and not index 5."


def test_k_is_rounded_down():
    w = np.arange(1.0, 11.0)
    out = prune_by_magnitude(w, 0.75)                      # 10 * 0.75 = 7.5 -> int -> 7
    assert int((out == 0).sum()) == 7, "k = int(size * fraction) rounds down: 7 of 10, not 8."


def test_a_matrix_keeps_its_shape_and_fraction():
    rng = np.random.default_rng(0)
    w = rng.normal(size=(8, 5))
    out = prune_by_magnitude(w, 0.5)
    assert out.shape == (8, 5), "Keep the shape of the input (flat indexing only inside the function)."
    assert sparsity(out) == 0.5, "Exactly 20 of the 40 entries should be zero."
    kept = np.abs(out[out != 0]).min()
    dropped = np.abs(w[out == 0]).max()
    assert dropped <= kept, "Every dropped weight must be smaller in magnitude than every kept weight (global threshold over the whole matrix)."


def test_the_input_is_not_modified_and_zero_fraction_is_a_copy():
    w = np.array([1.0, -2.0, 3.0])
    out = prune_by_magnitude(w, 0.0)
    assert out.tolist() == [1.0, -2.0, 3.0] and out is not w, "fraction 0 returns an equal copy."
    prune_by_magnitude(w, 0.66)
    assert w.tolist() == [1.0, -2.0, 3.0], "Do not modify the caller's array: work on a copy."


def test_bad_fractions_are_rejected():
    for bad in (-0.1, 1.0, 1.5):
        with pytest.raises(ValueError):
            prune_by_magnitude(np.ones(4), bad)


def test_sparsity():
    assert sparsity(np.array([0.0, 1.0, 0.0, 2.0])) == 0.5, "sparsity = the fraction of entries that are exactly 0."
    assert sparsity(np.ones((3, 3))) == 0.0, "No zeros: sparsity 0."
