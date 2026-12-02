import numpy as np
import pandas as pd

from solution import seasonal_strength, strength

def make_demand(start="2021-01-01", n_days=1461, seed=0):
    r = np.random.default_rng(seed)
    idx = pd.date_range(start, periods=n_days, freq="D")
    t = np.arange(n_days)
    level = 200 + 0.09 * t - 0.06 * np.maximum(t - 1100, 0)               # growth slows after day 1100
    weekly = np.array([0.85, 0.88, 0.92, 0.97, 1.12, 1.25, 1.01])         # Monday .. Sunday
    weekly = weekly / weekly.mean()
    yearly = 1 + 0.15 * np.sin(2 * np.pi * (idx.dayofyear - 100) / 365.25)
    promo = (r.random(n_days) < 0.07).astype(int)
    holiday = np.isin(idx.strftime("%m-%d"), ["01-01", "08-15", "10-02", "12-25"]).astype(int)
    noise = np.zeros(n_days)
    for i in range(1, n_days):                                             # a little autocorrelation in the noise
        noise[i] = 0.3 * noise[i - 1] + r.normal(0, 0.06)
    mean = level * weekly[idx.dayofweek] * yearly * np.where(promo == 1, 1.25, 1.0) * np.where(holiday == 1, 0.8, 1.0)
    sales = np.round(mean * np.exp(noise), 1)
    return pd.DataFrame({"sales": sales, "promo": promo, "holiday": holiday}, index=idx)


def test_strength_formula():
    r = np.array([1.0, -1.0, 1.0, -1.0])
    assert abs(strength(np.zeros(4), r)) < 1e-12, "a component that is always 0 explains nothing: strength 0."
    assert abs(strength(100 * np.array([1.0, 2, 3, 4]), r) - (1 - 1 / np.var(100 * np.array([1.0, 2, 3, 4]) + r))) < 1e-12, "1 - Var(R) / Var(C + R)."
    assert strength(np.array([1.0, 2.0, 3.0, 4.0]), np.zeros(4)) == 1.0, "no remainder: strength 1."


def test_negative_values_are_clipped_and_zero_variance_is_safe():
    r = np.array([1.0, -2.0, 3.0, -1.0, 2.0])
    assert strength(-0.5 * r, r) == 0.0, "Var(C + R) can be smaller than Var(R); the strength is then reported as 0, not negative."
    assert strength(np.zeros(3), np.zeros(3)) == 0.0, "a series with no variance has strength 0 (avoid dividing by zero)."


def test_weekly_strength_of_the_demand_series():
    y = np.log(make_demand(n_days=730, seed=0)["sales"])
    s = seasonal_strength(y, 7)
    assert 0.6 < s < 0.95, f"strength {s:.3f}: the weekly pattern of this series is strong (about 0.76)."


def test_white_noise_has_no_season():
    w = pd.Series(np.random.default_rng(0).normal(size=700), index=pd.date_range("2022-01-01", periods=700))
    assert seasonal_strength(w, 7) < 0.05, "white noise has no seasonal pattern: strength near 0."


def test_a_pure_season_has_strength_near_one():
    t = np.arange(364)
    y = pd.Series(10 + 3 * np.sin(2 * np.pi * t / 7) + np.random.default_rng(1).normal(0, 0.05, 364), index=pd.date_range("2022-01-01", periods=364))
    assert seasonal_strength(y, 7) > 0.97, "a series that is almost a pure season must have seasonal strength near 1: strength = max(0, 1 - var(remainder) / var(seasonal + remainder))."
