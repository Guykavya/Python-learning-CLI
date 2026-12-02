import math
import warnings

import numpy as np

from solution import cross_entropy_with_logits as ce


def naive(z, y):
    p = np.exp(z) / np.exp(z).sum(axis=1, keepdims=True)
    return float(-np.mean(np.log(p[np.arange(len(y)), y])))


def test_one_example_by_hand():
    got = ce(np.array([[0.0, np.log(3.0)]]), np.array([1]))
    assert abs(got - (-math.log(0.75))) < 1e-12, (
        f"softmax([0, ln 3]) = [0.25, 0.75], so the loss for class 1 is -log 0.75 = 0.2877; got {got}. "
        "Is the sign right (a loss is >= 0)?")
    got0 = ce(np.array([[0.0, np.log(3.0)]]), np.array([0]))
    assert abs(got0 - math.log(4.0)) < 1e-12, f"for class 0 the loss is -log 0.25 = ln 4 = 1.3863, got {got0}: pick the column of the TRUE class."


def test_mean_not_sum():
    z = np.array([[0.0, np.log(3.0)], [0.0, np.log(3.0)]])
    got = ce(z, np.array([0, 1]))
    expected = (math.log(4.0) - math.log(0.75)) / 2
    assert abs(got - 2 * expected) > 1e-6, "you returned the SUM over the rows: the loss is the MEAN over the N examples."
    assert abs(got - expected) < 1e-12, (
        f"expected the mean of ln 4 and -log 0.75 = {expected:.4f}, got {got}. Each row uses its own label y[i].")


def test_uniform_logits_give_log_c():
    got = ce(np.zeros((4, 5)), np.array([0, 1, 2, 3]))
    assert abs(got - math.log(5)) < 1e-12, f"all-zero logits over 5 classes give p = 1/5 everywhere, so the loss is ln 5 = 1.6094; got {got}."


def test_huge_logits_are_finite_and_right():
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        try:
            wrong = ce(np.array([[1000.0, 0.0]]), np.array([1]))
            right = ce(np.array([[1000.0, 0.0]]), np.array([0]))
            big = ce(np.array([[1000.0, 1001.0, 999.0]]), np.array([1]))
        except RuntimeWarning as w:
            raise AssertionError(f"NumPy warned ({w}): exp(1000) overflowed or log(0) was taken. Subtract the row max first.") from None
    assert math.isfinite(wrong) and abs(wrong - 1000.0) < 1e-9, (
        f"a confident WRONG prediction by a margin of 1000 costs 1000, got {wrong}. Use z_y - max - log(sum(exp(z - max))).")
    assert abs(right) < 1e-12, f"a confident RIGHT prediction costs about 0, got {right}."
    expected = -(1.0 - math.log(math.exp(1.0) + 1.0 + math.exp(-1.0)))
    assert abs(big - expected) < 1e-12, f"logits [1000, 1001, 999] behave like [1, 2, 0]: expected {expected:.6f}, got {big}."


def test_matches_the_naive_formula_on_small_logits():
    r = np.random.default_rng(0)
    for N, C in [(6, 4), (10, 3), (1, 10)]:
        z = r.normal(size=(N, C)); y = r.integers(0, C, N)
        got = ce(z, y)
        assert abs(got - naive(z, y)) < 1e-12, f"on small logits the result must equal -mean(log(softmax(z)[i, y[i]])), shape {(N, C)}."
    assert isinstance(got, float), f"return a Python float, got {type(got).__name__}."
