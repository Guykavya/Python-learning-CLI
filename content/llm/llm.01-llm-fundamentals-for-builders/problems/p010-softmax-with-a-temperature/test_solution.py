import math

import pytest

from solution import softmax

S = {"a": 0.0, "b": math.log(3)}


def entropy(d):
    return -sum(p * math.log(p) for p in d.values() if p > 0)


def test_hand_values():
    d = softmax(S)
    assert d["a"] == pytest.approx(0.25) and d["b"] == pytest.approx(0.75), "exp(0) : exp(ln 3) = 1 : 3."
    d2 = softmax(S, 2.0)
    assert d2["b"] == pytest.approx(math.sqrt(3) / (1 + math.sqrt(3))), "temperature divides the scores before exp."


def test_probabilities_sum_to_one():
    for t in (0.3, 1.0, 5.0):
        assert sum(softmax({"x": 1.0, "y": 2.0, "z": -3.0}, t).values()) == pytest.approx(1.0), f"At temperature {t} the probabilities must sum to 1: divide by the total after exp, and subtract the max score for stability."


def test_large_scores_do_not_overflow():
    d = softmax({"a": 1000.0, "b": 999.0, "c": 0.0})
    assert d["a"] == pytest.approx(1 / (1 + math.exp(-1)), rel=1e-9) and d["c"] == pytest.approx(0.0, abs=1e-12), "subtract the maximum score before exp: exp(1000) overflows."


def test_temperature_zero_is_greedy_and_ties_share():
    assert softmax(S, 0) == {"a": 0.0, "b": 1.0}, "At temperature 0 the highest score gets probability 1.0 and every other token 0.0: do not divide by 0."
    d = softmax({"a": 2.0, "b": 2.0, "c": 1.0}, 0)
    assert d == {"a": 0.5, "b": 0.5, "c": 0.0}, "tied maxima share the probability equally."


def test_low_temperature_approaches_greedy_and_high_temperature_flattens():
    assert softmax(S, 0.01)["b"] > 0.999999, "A very small temperature must be almost greedy: divide the scores by the temperature before exp (and subtract the max so exp does not overflow)."
    ents = [entropy(softmax({"a": 0.0, "b": 1.0, "c": 2.0}, t)) for t in (0.2, 0.5, 1.0, 3.0, 20.0)]
    assert ents == sorted(ents), "a higher temperature gives a higher entropy (a flatter distribution)."
    assert ents[-1] == pytest.approx(math.log(3), abs=0.01), "at a very high temperature every token is about equally likely."


def test_invalid_input():
    with pytest.raises(ValueError):
        softmax(S, -1.0)
    with pytest.raises(ValueError):
        softmax({})
