import random

from conftest import SimulatedJudge
from solution import debiased_preference, first_position_rate, position_flip_rate


class Always:
    """A judge that always names one position, whatever it sees."""
    def __init__(self, letter):
        self.letter = letter

    def pairwise(self, a, b):
        return self.letter


class Honest:
    def pairwise(self, a, b):
        return "A" if a >= b else "B"


PAIRS = [(0.9, 0.4), (0.3, 0.8), (0.7, 0.2), (0.5, 0.6), (0.9, 0.1)]


def test_exact_behaviour_with_scripted_judges():
    assert first_position_rate(Always("A"), 20) == 1.0 and first_position_rate(Always("B"), 20) == 0.0 and first_position_rate(Always("A"), 0) == 0.0, "first_position_rate is the share of verdicts that are 'A'; with 0 trials it must be 0.0, not a division error."
    assert position_flip_rate(Always("A"), PAIRS) == 1.0, "a judge that always says A picks the same POSITION in both orders: every pair flips."
    assert position_flip_rate(Honest(), PAIRS) == 0.0 and position_flip_rate(Honest(), []) == 0.0, "A judge that follows the answers, not the positions, must never flip; with no pairs the flip rate is 0.0."
    assert debiased_preference(Honest(), PAIRS) == {"x_wins": 3, "y_wins": 2, "ties": 0}, "x = first element of the pair: (0.9, 0.4) x wins, (0.3, 0.8) y wins, ..."
    assert debiased_preference(Always("B"), PAIRS) == {"x_wins": 0, "y_wins": 0, "ties": 5}, "A judge that always says 'B' picks the second position in both orders, so every pair must be a tie."


def test_a_biased_simulated_judge_is_detected():
    unbiased = first_position_rate(SimulatedJudge(accuracy=1.0, position_bias=0.0, seed=1), 600)
    biased = first_position_rate(SimulatedJudge(accuracy=1.0, position_bias=0.3, seed=1), 600)
    assert 0.42 <= unbiased <= 0.58, f"an unbiased judge picks the first position about half the time: {unbiased:.2f}"
    assert 0.72 <= biased <= 0.88, f"position_bias 0.3 should give about 0.8 first-position verdicts: {biased:.2f}"


def test_flip_rate_and_debiased_counts_with_the_simulated_judge():
    pairs = [(0.9, 0.2)] * 60 + [(0.2, 0.9)] * 60
    clean = SimulatedJudge(accuracy=1.0, seed=2)
    assert position_flip_rate(clean, pairs) == 0.0 and debiased_preference(clean, pairs) == {"x_wins": 60, "y_wins": 60, "ties": 0}, "A judge that is always right must never flip, and debiased_preference must count each pair once for x or y."
    noisy = SimulatedJudge(accuracy=0.8, seed=3)
    rate = position_flip_rate(noisy, pairs)
    assert 0.2 <= rate <= 0.45, f"with accuracy 0.8 a pair flips when exactly one of two calls errs: about 2 * 0.8 * 0.2 = 0.32, got {rate:.2f}"
    d = debiased_preference(SimulatedJudge(accuracy=0.8, seed=3), pairs)
    assert d["x_wins"] + d["y_wins"] + d["ties"] == 120 and d["ties"] > 0 and d["x_wins"] > 25 and d["y_wins"] > 25, "Every pair gives exactly one of x_wins, y_wins or ties (120 judged orders in total); a noisy judge must give some ties but not too many."


def test_equal_pairs_show_position_bias_as_flips():
    equal = [(0.5, 0.5)] * 200
    low = position_flip_rate(SimulatedJudge(position_bias=0.0, seed=4), equal)
    high = position_flip_rate(SimulatedJudge(position_bias=0.45, seed=4), equal)
    assert high > low + 0.2, f"two equal answers: a biased judge says 'A' both times far more often ({low:.2f} vs {high:.2f})."
