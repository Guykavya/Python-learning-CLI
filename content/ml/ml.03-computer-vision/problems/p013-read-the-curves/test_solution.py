import pytest

from solution import curve_verdict

NAN, INF = float("nan"), float("inf")

CURVES = {
    "healthy run": ([2.3, 1.0, 0.5, 0.3, 0.25], [2.3, 1.1, 0.6, 0.45, 0.42], "good",
                    "both losses fell and stayed close: no rule applies."),
    "validation turned up": ([2.3, 0.8, 0.3, 0.1, 0.05], [2.3, 0.9, 0.5, 0.6, 0.8], "overfit",
                             "val[-1] = 0.8 is more than 10% above its best 0.5."),
    "big gap, val still falling": ([2.0, 0.5, 0.1, 0.05, 0.02], [2.1, 1.0, 0.8, 0.7, 0.65], "overfit",
                                   "val[-1] = 0.65 is more than twice train[-1] = 0.02, even though val never rose."),
    "barely learned": ([2.3, 2.1, 1.9, 1.8, 1.75], [2.3, 2.1, 2.0, 1.9, 1.85], "underfit",
                       "train[-1] = 1.75 is more than half of train[0] = 2.3."),
    "nan in both": ([2.3, 1.5, NAN, NAN], [2.3, 1.6, NAN, NAN], "diverged",
                    "a nan loss is a divergence. nan == nan is False: use math.isfinite."),
    "exploding": ([2.3, 3.5, 8.0, 40.0], [2.3, 3.0, 9.0, 50.0], "diverged",
                  "the last training loss is larger than the first."),
    "inf in validation only": ([2.3, 1.0, 0.5], [2.3, 1.2, INF], "diverged",
                               "check BOTH lists for non-finite values."),
    "underfit with rising val": ([2.3, 2.2, 2.1], [2.0, 1.8, 2.5], "underfit",
                                 "rule 2 comes before rule 3: the training loss did not halve, so it is underfit."),
}


@pytest.mark.parametrize("name", list(CURVES))
def test_hand_made_curves(name):
    train, val, want, why = CURVES[name]
    got = curve_verdict(train, val)
    assert got == want, f"{name}: train {train}, val {val} -> expected {want!r}, got {got!r}. {why}"


def test_boundaries_use_strict_comparisons():
    assert curve_verdict([2.0, 1.0], [2.0, 1.5]) == "good", (
        "train fell from 2.0 to exactly 1.0 (half): rule 2 needs train[-1] > 0.5 * train[0], so this is not underfit.")
    assert curve_verdict([2.0, 1.01], [2.0, 1.5]) == "underfit", "1.01 is more than half of 2.0: underfit."
    assert curve_verdict([2.0, 2.0], [2.0, 1.0]) == "underfit", "an unchanged training loss is not 'diverged' (needs >), but underfit."
    assert curve_verdict([1.0, 0.4, 0.3], [1.0, 0.5, 0.54]) == "good", "0.54 is less than 10% above the best 0.5 and less than 2 x 0.3."
    assert curve_verdict([1.0, 0.4, 0.3], [1.0, 0.5, 0.56]) == "overfit", "0.56 is more than 10% above the best 0.5."


def test_tuples_and_inputs_unchanged():
    train, val = [2.3, 1.0, 0.5, 0.3, 0.25], [2.3, 1.1, 0.6, 0.45, 0.42]
    keep = (list(train), list(val))
    assert curve_verdict(tuple(train), tuple(val)) == "good", "tuples must work as well as lists."
    curve_verdict(train, val)
    assert (train, val) == keep, "do not modify the input lists (no sort or pop on them)."


@pytest.mark.parametrize("train, val", [([1.0, 0.5], [1.0]), ([1.0], [1.0]), ([], [])])
def test_bad_input_raises(train, val):
    with pytest.raises(ValueError):
        curve_verdict(train, val)
