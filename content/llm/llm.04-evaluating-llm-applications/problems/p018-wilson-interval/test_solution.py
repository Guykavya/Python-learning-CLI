import pytest
from statsmodels.stats.proportion import proportion_confint

from solution import wilson_interval


@pytest.mark.parametrize("k,n,low,high", [(8, 10, 0.4902, 0.9433), (0, 10, 0.0, 0.2775), (10, 10, 0.7225, 1.0), (50, 100, 0.4038, 0.5962), (1, 20, 0.0089, 0.2361)])
def test_hand_checked(k, n, low, high):
    lo, hi = wilson_interval(k, n)
    assert (lo, hi) == pytest.approx((low, high), abs=2e-4), f"{k}/{n}: expected ({low}, {high})"


@pytest.mark.parametrize("k,n", [(3, 7), (20, 44), (0, 5), (5, 5), (36, 36)])
def test_agrees_with_a_library_and_stays_inside_zero_one(k, n):
    lo, hi = wilson_interval(k, n)
    ref = proportion_confint(k, n, alpha=0.05, method="wilson")
    assert (lo, hi) == pytest.approx(ref, abs=2e-4), "the library uses z = 1.959964; the interval must match to 4 digits."
    assert 0.0 <= lo <= k / n <= hi <= 1.0, "The interval must lie inside [0, 1] and contain the observed rate k/n: clip nothing by hand, use the Wilson formula."


def test_the_interval_narrows_with_more_data():
    widths = [wilson_interval(n // 2, n)[1] - wilson_interval(n // 2, n)[0] for n in (10, 40, 160, 640)]
    assert widths == sorted(widths, reverse=True), "four times the data: about half the width."


def test_extreme_proportions_are_not_certain():
    assert wilson_interval(0, 10)[1] > 0.2 and wilson_interval(10, 10)[0] < 0.8, "0 of 10 does not mean the true rate is 0."


def test_invalid_input():
    for args in [(1, 0), (-1, 5), (6, 5), (0, -3)]:
        with pytest.raises(ValueError):
            wilson_interval(*args)
    assert wilson_interval(5, 10, z=2.576)[0] < wilson_interval(5, 10)[0], "a larger z gives a wider interval."
