import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.seasonal import seasonal_decompose

from solution import decompose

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


def test_example():
    t, s, r = decompose([1, 2, 3, 1, 2, 3, 1, 2, 3], 3)
    nan = np.nan
    assert np.allclose(t, [nan, 2, 2, 2, 2, 2, 2, 2, nan], equal_nan=True), "an odd season: the mean of 3 values centred on t; the first and last value have no full window (NaN)."
    assert np.allclose(s, [-1, 0, 1, -1, 0, 1, -1, 0, 1]), "the seasonal pattern is the mean of the detrended values at each position, shifted to sum to 0."
    assert np.allclose(r, [nan, 0, 0, 0, 0, 0, 0, 0, nan], equal_nan=True), "the remainder is series minus trend minus seasonal, and it is NaN wherever the trend is NaN."


@pytest.mark.parametrize("m,n", [(7, 300), (4, 120), (12, 150)])
def test_matches_statsmodels(m, n):
    y = make_demand(n_days=n, seed=1)["sales"]
    ref = seasonal_decompose(y, model="additive", period=m)
    t, s, r = decompose(y, m)
    assert len(t) == len(s) == len(r) == n, "all three components have the length of the series."
    assert np.allclose(t, ref.trend.to_numpy(), equal_nan=True, atol=1e-8), f"trend differs for m={m}: an even season needs the 2 x m average (half weights at both ends)."
    assert np.allclose(s, ref.seasonal.to_numpy(), atol=1e-8), f"seasonal differs for m={m}: mean of the detrended values per position, then subtract their mean."
    assert np.allclose(r, ref.resid.to_numpy(), equal_nan=True, atol=1e-8), "remainder = y - trend - seasonal."


def test_components_add_up_and_pattern_sums_to_zero():
    y = make_demand(n_days=100, seed=3)["sales"].to_numpy()
    t, s, r = decompose(y, 7)
    ok = ~np.isnan(t)
    assert np.allclose((t + s + r)[ok], y[ok]), "trend + seasonal + remainder must give back y."
    assert abs(s[:7].sum()) < 1e-9, "the seven seasonal values add up to 0."
    assert np.isnan(t[:3]).all() and np.isnan(t[-3:]).all() and not np.isnan(t[3:-3]).any(), "with m = 7 the first 3 and the last 3 trend values are NaN."
