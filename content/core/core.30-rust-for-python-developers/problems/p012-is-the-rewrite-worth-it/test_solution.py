import math

import pytest

from solution import overall_speedup, worth_it


def test_chapter_table_values():
    assert overall_speedup(0.1, 10) == pytest.approx(100 / 91), "10% of the time made 10x faster: 1 / (0.9 + 0.01) = 1.0989."
    assert overall_speedup(0.5, 10) == pytest.approx(100 / 55), "50% at 10x: 1 / (0.5 + 0.05) = 1.818."
    assert overall_speedup(0.9, 10) == pytest.approx(100 / 19), "90% at 10x: 1 / (0.1 + 0.09) = 5.263, not 10."
    assert overall_speedup(0.99, 10) == pytest.approx(1 / 0.109), "99% at 10x: 1 / (0.01 + 0.099) = 9.174."
    assert overall_speedup(0.5, 1000) == pytest.approx(1 / 0.5005), "50% at 1000x is only about 2x."
    assert overall_speedup(0.99, 1000) == pytest.approx(1 / 0.01099), "99% at 1000x: 1 / (0.01 + 0.00099) = 90.99."


def test_report_example_from_the_chapter():
    assert overall_speedup(0.6, 30) == pytest.approx(100 / 42), "60 s of 100 s made 30x faster: 40 + 2 = 42 s, about 2.38x."


def test_fraction_zero_changes_nothing():
    assert overall_speedup(0, 10) == pytest.approx(1.0), "If the part takes none of the time, speeding it up changes nothing."
    assert overall_speedup(0.0, 1000) == pytest.approx(1.0), "Fraction 0 gives 1 for any speedup."


def test_fraction_one_is_the_whole_speedup():
    assert overall_speedup(1, 4) == pytest.approx(4.0), "If the part is the whole program, the overall speedup is its speedup."
    assert overall_speedup(1.0, 0.5) == pytest.approx(0.5), "A part that is the whole program and 2x slower: 0.5 (sum_list case)."


def test_speedup_one_changes_nothing():
    assert overall_speedup(0.7, 1) == pytest.approx(1.0), "A part that is not faster leaves the program as it was."


def test_slowdown_is_below_one():
    assert overall_speedup(0.5, 0.5) == pytest.approx(1 / 1.5), "Half the time made 2x slower: new time 0.5 + 1.0 = 1.5."


def test_infinite_speedup_gives_the_limit():
    assert overall_speedup(0.9, math.inf) == pytest.approx(10.0), "A free part of 90% leaves 10% of the time: 10x at best."
    assert overall_speedup(0.1, math.inf) == pytest.approx(1 / 0.9), "A free part of 10% gives at most 1.11x."
    assert overall_speedup(0, math.inf) == pytest.approx(1.0), "Nothing to speed up: 1."


def test_everything_free_is_infinite():
    assert overall_speedup(1, math.inf) == math.inf, "The new time is 0, so the speedup is infinite (no ZeroDivisionError)."


@pytest.mark.parametrize("fraction", [-0.1, 1.01, 2, -5])
def test_bad_fraction_raises(fraction):
    with pytest.raises(ValueError):
        overall_speedup(fraction, 10)


@pytest.mark.parametrize("speedup", [0, -1, -math.inf])
def test_bad_speedup_raises(speedup):
    with pytest.raises(ValueError):
        overall_speedup(0.5, speedup)


def test_worth_it_basic():
    assert worth_it(0.6, 30, 2.0) is True, "2.38x is at least 2x."
    assert worth_it(0.1, 1000, 1.2) is False, "10% of the time can never give more than 1.11x."
    assert worth_it(0.9, 1000, 5) is True, "90% at 1000x is about 9.9x."


def test_worth_it_counts_an_exact_match():
    assert worth_it(1.0, 2, 2.0) is True, "Exactly 2.0 reaches a minimum of 2.0: use >=, not >."
    assert worth_it(0.0, 5, 1.0) is True, "Overall 1.0 reaches a minimum of 1.0."
    assert worth_it(0.0, 5, 1.01) is False, "Overall 1.0 does not reach 1.01."


def test_worth_it_infinite():
    assert worth_it(1, math.inf, 1e12) is True, "An infinite overall speedup reaches any minimum."
    assert worth_it(0.5, math.inf, 2.5) is False, "50% free gives at most 2x."


def test_worth_it_validates_like_overall_speedup():
    with pytest.raises(ValueError):
        worth_it(1.5, 10, 2)
    with pytest.raises(ValueError):
        worth_it(0.5, 0, 2)
