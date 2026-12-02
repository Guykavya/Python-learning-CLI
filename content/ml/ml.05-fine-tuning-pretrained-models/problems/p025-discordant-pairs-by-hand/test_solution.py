import numpy as np
import pytest

from solution import discordant


def test_example():
    assert tuple(discordant([1, 1, 0, 1, 0, 1, 1, 0], [1, 0, 1, 1, 0, 0, 1, 1])) == (2, 2, 0.0), "b = 2, c = 2, so the accuracies are equal."


def test_matches_a_loop_and_the_accuracies():
    rng = np.random.default_rng(0)
    for n in (1, 7, 500):
        ca, cb = rng.random(n) < 0.8, rng.random(n) < 0.7
        b = sum(1 for x, z in zip(ca, cb) if x and not z)
        c = sum(1 for x, z in zip(ca, cb) if z and not x)
        got = discordant(ca, cb)
        assert got[0] == b and got[1] == c, f"n={n}: expected b={b}, c={c}, got {got[:2]}."
        assert abs(got[2] - (ca.mean() - cb.mean())) < 1e-12, "diff must equal acc_A - acc_B = (b - c) / n."


def test_types_and_int_input():
    b, c, d = discordant(np.array([1, 0, 1]), np.array([0, 0, 1]))
    assert (b, c) == (1, 0), "0/1 integer arrays must work: convert to bool before using ~ (on ints ~1 is -2)."
    assert type(b) is int and type(c) is int and type(d) is float, "return (int, int, float)."


def test_bad_lengths():
    with pytest.raises(ValueError):
        discordant([True, False], [True])
    with pytest.raises(ValueError):
        discordant([], [])
