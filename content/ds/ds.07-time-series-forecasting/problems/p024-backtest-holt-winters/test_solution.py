import numpy as np
import pandas as pd
import pytest

from solution import f_hw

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

def backtest(y, forecaster, h=14, initial=500, step=14, window=None, X=None):
    rows = []
    for o in range(initial, len(y) - h + 1, step):
        lo = 0 if window is None else max(0, o - window)
        fc = np.asarray(forecaster(y.iloc[lo:o], h, X_tr=None if X is None else X.iloc[lo:o],
                                   X_future=None if X is None else X.iloc[o:o + h]), dtype=float)
        for k in range(h):
            rows.append((y.index[o - 1], y.index[o + k], k + 1, float(y.iloc[o + k]), fc[k]))
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])


def snaive(y_train, h, X_tr=None, X_future=None, m=7):
    last = y_train.to_numpy()[-m:]
    return np.array([last[k % m] for k in range(h)])


def naive(y_train, h, X_tr=None, X_future=None):
    return np.full(h, y_train.iloc[-1])


def mae(bt):
    return float((bt["actual"] - bt["forecast"]).abs().mean())


def test_forecast_shape_scale_and_no_peeking():
    y = make_demand(n_days=600, seed=0)["sales"]
    fc = f_hw(y.iloc[:500], 14)
    assert isinstance(fc, np.ndarray) and fc.shape == (14,) and np.all(np.isfinite(fc)), "return a NumPy array of h finite numbers."
    assert 0.5 * y.iloc[470:500].mean() < fc.mean() < 1.6 * y.iloc[470:500].mean(), "the forecast must be on the ORIGINAL scale (apply np.exp to the log-scale forecast)."
    y_bad = y.copy()
    y_bad.iloc[500:] = 1e6
    assert np.allclose(fc, f_hw(y_bad.iloc[:500], 14)), "the forecast may only depend on y_train."


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_beats_the_baselines_in_a_backtest(seed):
    y = make_demand(n_days=730, seed=seed)["sales"]
    kw = dict(h=14, initial=500, step=28)
    hw, sn, nv = backtest(y, f_hw, **kw), backtest(y, snaive, **kw), backtest(y, naive, **kw)
    assert hw["origin"].nunique() == 8, f"seed {seed}: the backtest must have 8 origins (initial 500, step 28, h 14)."
    assert mae(hw) < mae(nv), f"MAE {mae(hw):.1f} vs naive {mae(nv):.1f}: the weekly pattern is large, a model that ignores it loses."
    assert mae(hw) < 0.95 * mae(sn), f"MAE {mae(hw):.1f} vs seasonal naive {mae(sn):.1f}: Holt-Winters (log, damped, additive season of 7) should beat repeating last week."
