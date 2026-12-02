import numpy as np
import pandas as pd
import pytest

from solution import skill_ci

def make_bt(errors, h=14, start="2023-01-01", noise=None):
    """A backtest frame with one row per (origin, step). Every row of origin i has |error| = errors[i] (times `noise` rows, if given)."""
    rows = []
    for i, e in enumerate(errors):
        origin = pd.Timestamp(start) + pd.Timedelta(days=14 * i)
        for k in range(h):
            f = 1.0 if noise is None else noise[i][k]
            rows.append((origin, origin + pd.Timedelta(days=k + 1), k + 1, 100.0, 100.0 + e * f))
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])


def test_a_backtest_has_zero_skill_against_itself():
    base = make_bt(np.random.default_rng(0).uniform(10, 30, 25))
    assert skill_ci(base, base) == (0.0, 0.0, 0.0), "identical backtests: skill 0, and every bootstrap sample also gives 0."


def test_half_the_error_gives_skill_one_half():
    eb = np.random.default_rng(1).uniform(10, 30, 25)
    point, lo, hi = skill_ci(make_bt(0.5 * eb), make_bt(eb))
    assert abs(point - 0.5) < 1e-9 and abs(lo - 0.5) < 1e-9 and abs(hi - 0.5) < 1e-9, "skill = 1 - mean error ratio = 0.5 at every origin, so every resample gives 0.5."


def test_interval_brackets_the_point_and_is_reproducible():
    r = np.random.default_rng(2)
    eb = r.uniform(10, 40, 30)
    em = eb * r.uniform(0.6, 1.1, 30)
    a = skill_ci(make_bt(em), make_bt(eb), n_boot=2000, seed=5)
    assert a[1] < a[0] < a[2], "the point estimate lies inside its own interval."
    assert a[2] - a[1] > 0.02, "a noisy ratio must give an interval with some width."
    assert skill_ci(make_bt(em), make_bt(eb), n_boot=2000, seed=5) == a, "the same seed must give the same interval."
    assert skill_ci(make_bt(em), make_bt(eb), n_boot=2000, seed=6) != a, "a different seed resamples differently."
    assert all(isinstance(v, float) for v in a), "return plain Python floats (point, low, high)."


def test_origins_are_resampled_not_days():
    r = np.random.default_rng(3)
    n_o = 30
    eb_rows = r.uniform(0.5, 1.5, (n_o, 14)) * 20
    factor = r.normal(0.9, 0.15, n_o)                           # one skill factor per origin
    bt_base = make_bt(np.ones(n_o), noise=eb_rows / 1.0)
    bt_model = make_bt(np.ones(n_o), noise=eb_rows * factor[:, None])
    point, lo, hi = skill_ci(bt_model, bt_base, n_boot=2000, seed=0)
    per_origin_m = (bt_model["actual"] - bt_model["forecast"]).abs().groupby(bt_model["origin"]).mean().to_numpy()
    per_origin_b = (bt_base["actual"] - bt_base["forecast"]).abs().groupby(bt_base["origin"]).mean().to_numpy()
    idx = np.random.default_rng(1).integers(0, n_o, (2000, n_o))
    expected_width = np.subtract(*np.percentile(1 - per_origin_m[idx].mean(1) / per_origin_b[idx].mean(1), [97.5, 2.5]))
    assert (hi - lo) > 0.7 * expected_width, "the interval is much too narrow: resample whole ORIGINS (positions of the per-origin errors), not the 14 rows of each origin as if they were independent."
    assert (hi - lo) < 1.4 * expected_width, "the interval must not be too wide either: bootstrap whole origins, not individual rows."


def test_different_origins_raise():
    a = make_bt(np.ones(10) * 10)
    b = make_bt(np.ones(10) * 10, start="2023-02-01")
    with pytest.raises(ValueError):
        skill_ci(a, b)
