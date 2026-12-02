import math

import pytest

from solution import early_stop

CURVE = [1.0, 0.8, 0.9, 0.7, 0.75, 0.76, 0.74, 0.8]


def test_stops_when_the_best_is_patience_epochs_old():
    assert early_stop(CURVE, 3) == (7, 4), (
        "best 0.7 at epoch 4; epochs 5, 6, 7 do not beat it, so at epoch 7 the best is 3 epochs old: stop at (7, 4). "
        "Count epochs from 1.")


def test_more_patience_waits_longer():
    assert early_stop(CURVE, 4) == (8, 4), "with patience 4 the best (epoch 4) is 4 epochs old at epoch 8."
    assert early_stop(CURVE, 5) == (8, 4), (
        "with patience 5 the rule never fires: return (number of epochs, best epoch).")


def test_returns_plain_ints():
    stop, best = early_stop(CURVE, 3)
    assert type(stop) is int and type(best) is int, "return two ints (epoch numbers), not floats or NumPy values."


def test_ties_keep_the_earlier_epoch():
    assert early_stop([0.5, 0.5, 0.5, 0.5], 2) == (3, 1), (
        "an equal loss is NOT an improvement (use <, not <=): the best stays at epoch 1, and at epoch 3 it is 2 epochs old.")


def test_patience_zero_stops_at_once():
    assert early_stop([3.0, 2.0, 1.0], 0) == (1, 1), (
        "patience 0 means 'do not wait at all': after epoch 1 the best is 0 epochs old, and 0 >= 0, so stop at (1, 1). "
        "Check the rule after updating the best, in every epoch.")


def test_patience_one():
    assert early_stop([1.0, 2.0, 0.5], 1) == (2, 1), "patience 1: the first epoch without improvement stops training."


def test_never_stops_on_a_falling_curve():
    assert early_stop([5.0, 4.0, 3.0, 2.0, 1.0], 1) == (5, 5), (
        "a loss that improves every epoch never triggers the rule: stop at the last epoch, best = last epoch.")


def test_min_delta():
    losses = [1.0, 0.995, 0.992, 0.985, 0.98]
    assert early_stop(losses, 2) == (5, 5), "without min_delta every small fall counts as an improvement."
    assert early_stop(losses, 2, min_delta=0.01) == (3, 1), (
        "with min_delta = 0.01 a loss must be below best - 0.01 to count: 0.995 and 0.992 are not, so stop at (3, 1).")


def test_nan_is_never_an_improvement():
    nan = float("nan")
    assert early_stop([1.0, nan, nan, 0.5], 2) == (3, 1), "a NaN loss is not an improvement (any comparison with NaN is False)."
    assert early_stop([1.0, nan, nan, 0.5], 3) == (4, 4), "after the NaNs a real improvement becomes the new best."


def test_the_chapter_run():
    losses = [0.3 + 0.001 * (e - 44) ** 2 for e in range(1, 201)]
    assert early_stop(losses, 8) == (52, 44), (
        "the chapter's run: best validation loss at epoch 44, patience 8, stopped after epoch 52.")
    assert math.isclose(losses[44 - 1], 0.3), "(sanity check of the test data)"


def test_bad_input():
    with pytest.raises(ValueError):
        early_stop([], 3)
    with pytest.raises(ValueError):
        early_stop([1.0], -1)
