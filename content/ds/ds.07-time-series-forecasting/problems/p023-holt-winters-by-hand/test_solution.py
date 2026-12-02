import numpy as np
import pandas as pd
import pytest
from statsmodels.tsa.holtwinters import ExponentialSmoothing

from solution import holt_winters_additive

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


def test_small_example_by_hand():
    fitted, fc = holt_winters_additive([10, 22, 13], 0.5, 0.2, 0.5, 2, 15, 1, [-5, 5], 4)
    assert np.allclose(fitted, [11, 21.4, 12.16]), "fitted_t = level + trend + season[t % m] with the states BEFORE the update (11 = 15 + 1 - 5)."
    assert np.allclose(fc, [24.424, 15.088, 26.512, 17.176]), "final states l=18.08, b=1.044, s=[-5.08, 5.3]; step k = l + k*b + s[(n + k - 1) % m]."


@pytest.mark.parametrize("a,b,g", [(0.3, 0.1, 0.2), (0.5, 0.05, 0.4), (0.1, 0.02, 0.1)])
def test_matches_statsmodels(a, b, g):
    y = make_demand(n_days=140, seed=0)["sales"].iloc[:120]
    s0 = np.array([-30, -20, -10, 0, 20, 40, 0.0])
    fitted, fc = holt_winters_additive(y, a, b, g, 7, 200.0, 0.3, s0, 6)
    ref = ExponentialSmoothing(y.reset_index(drop=True), trend="add", seasonal="add", seasonal_periods=7, initialization_method="known",
                               initial_level=200.0, initial_trend=0.3, initial_seasonal=s0).fit(smoothing_level=a, smoothing_trend=b, smoothing_seasonal=g, optimized=False)
    assert np.allclose(fitted, ref.fittedvalues.to_numpy(), atol=1e-8), "fitted values differ: check the order of the three updates (all use the OLD level, trend and season)."
    assert np.allclose(fc, ref.forecast(6).to_numpy(), atol=1e-8), "the first six forecast steps use the final level, trend and the seasonal values of the last season."


def test_forecast_beyond_one_season_is_periodic_with_a_linear_trend():
    y = make_demand(n_days=100, seed=2)["sales"]
    _, fc = holt_winters_additive(y, 0.2, 0.05, 0.1, 7, 200.0, 0.3, [-30, -20, -10, 0, 20, 40, 0.0], 21)
    d = fc[7:] - fc[:-7]
    assert np.allclose(d, d[0]), "step k + 7 differs from step k by exactly 7 * trend (same season position, trend continues)."
    assert abs(d[0]) < 7 * 5, "(sanity) a plausible trend."


def test_inputs_are_not_modified_and_h_zero():
    s0 = [-5.0, 5.0]
    y = np.array([10.0, 22.0, 13.0])
    holt_winters_additive(y, 0.5, 0.2, 0.5, 2, 15, 1, s0, 2)
    assert s0 == [-5.0, 5.0] and np.array_equal(y, [10, 22, 13]), "do not modify season0 or y (copy the states)."
    fitted, fc = holt_winters_additive(y, 0.5, 0.2, 0.5, 2, 15, 1, s0, 0)
    assert len(fc) == 0 and len(fitted) == 3, "with h = 0 the forecast is empty and fitted has one value per observation."
