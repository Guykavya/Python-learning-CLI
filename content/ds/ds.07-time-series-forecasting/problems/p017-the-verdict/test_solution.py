import numpy as np
import pandas as pd
import pytest

from solution import verdict

def make_bt(errors, h=14, start="2023-01-01", noise=None):
    """A backtest frame with one row per (origin, step). Every row of origin i has |error| = errors[i] (times `noise` rows, if given)."""
    rows = []
    for i, e in enumerate(errors):
        origin = pd.Timestamp(start) + pd.Timedelta(days=14 * i)
        for k in range(h):
            f = 1.0 if noise is None else noise[i][k]
            rows.append((origin, origin + pd.Timedelta(days=k + 1), k + 1, 100.0, 100.0 + e * f))
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])


def test_three_clear_cases():
    eb = np.random.default_rng(0).uniform(10, 30, 30)
    base = make_bt(eb)
    assert verdict("half", make_bt(0.5 * eb), base) == "beats", "an interval entirely above 0 is a win."
    assert verdict("1.5x", make_bt(1.5 * eb), base) == "worse", "an interval entirely below 0 is a loss."
    assert verdict("same", base, base) == "no better", "a copy of the baseline is not an improvement."


def test_noise_is_not_a_win():
    r = np.random.default_rng(1)
    eb = r.uniform(10, 30, 30)
    em = eb * np.where(np.arange(30) % 2 == 0, 0.8, 1.25)
    assert verdict("noisy", make_bt(em), make_bt(eb)) == "no better", "ratios alternating 0.8 / 1.25 average to about 1.02: no evidence either way."


def test_a_positive_point_estimate_with_an_interval_over_zero():
    eb = np.full(12, 20.0)
    em = eb * np.array([0.5, 1.4, 0.6, 1.3, 0.7, 1.2, 0.5, 1.4, 0.6, 1.3, 0.7, 1.2])      # mean ratio 0.95: skill +0.05
    bt_m, bt_b = make_bt(em), make_bt(eb)
    assert 1 - em.mean() / eb.mean() > 0, "(setup) the point estimate is positive."
    assert verdict("lucky", bt_m, bt_b) == "no better", "12 origins whose ratios swing between 0.5 and 1.4: the interval contains 0, so no win may be claimed."


def test_different_origins_name_the_model():
    with pytest.raises(ValueError) as err:
        verdict("my model", make_bt(np.ones(8) * 10), make_bt(np.ones(8) * 10, start="2023-03-01"))
    assert "my model" in str(err.value), "put the model name in the error message."


def test_returns_only_the_three_words():
    eb = np.random.default_rng(3).uniform(10, 30, 20)
    assert {verdict("a", make_bt(0.5 * eb), make_bt(eb)), verdict("b", make_bt(2 * eb), make_bt(eb)), verdict("c", make_bt(eb), make_bt(eb))} == {"beats", "worse", "no better"}, "verdict must return exactly one of beats, worse, no better: a model clearly better, clearly worse and identical to the baseline must give the three words."
