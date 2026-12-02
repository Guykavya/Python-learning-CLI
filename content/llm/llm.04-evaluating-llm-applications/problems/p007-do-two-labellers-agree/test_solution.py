import pytest

from solution import cohens_kappa


def test_hand_checked():
    a = [1, 1, 1, 1, 1, 1, 0, 0, 0, 0]
    b = [1, 1, 1, 1, 1, 0, 0, 0, 0, 1]
    assert cohens_kappa(a, b) == pytest.approx(0.28 / 0.48), "observed 0.8, expected 0.52."


def test_perfect_chance_and_worse_than_chance():
    assert cohens_kappa(["x", "y", "x"], ["x", "y", "x"]) == 1.0, "Perfect agreement must give a kappa of exactly 1.0."
    assert cohens_kappa([1, 0, 1, 0], [1, 1, 0, 0]) == pytest.approx(0.0), "agreement exactly as often as chance: 0."
    assert cohens_kappa([1, 0, 1, 0], [0, 1, 0, 1]) == pytest.approx(-1.0), "Systematic disagreement must give -1: kappa = (observed - expected) / (1 - expected), with no clipping at 0."


def test_high_agreement_can_still_be_chance_level():
    a = [1] * 9 + [0]
    b = [1] * 8 + [0, 1]
    assert 0.8 <= sum(x == y for x, y in zip(a, b)) / 10 and cohens_kappa(a, b) < 0.0, "80% raw agreement, but both say 1 most of the time: kappa is below zero."


def test_a_single_label_used_by_both_is_agreement():
    assert cohens_kappa(["ok"] * 5, ["ok"] * 5) == 1.0, "expected agreement is 1: define kappa as 1.0 instead of dividing by zero."


def test_strings_and_validation():
    assert cohens_kappa(["pass", "fail", "pass", "pass"], ["pass", "fail", "fail", "pass"]) == pytest.approx(0.5), "Labels may be strings: count agreement per label, not per number."
    for a, b in [([], []), ([1, 2], [1])]:
        with pytest.raises(ValueError):
            cohens_kappa(a, b)
