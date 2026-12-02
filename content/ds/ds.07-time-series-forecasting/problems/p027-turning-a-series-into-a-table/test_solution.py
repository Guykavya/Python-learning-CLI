import numpy as np
import pandas as pd
import pytest

from solution import lag_table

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
    y = pd.Series([5.0, 7, 6, 9, 8, 10], index=pd.date_range("2024-01-01", periods=6))
    X, t = lag_table(y, [1, 2], [3])
    assert list(X.columns) == ["lag1", "lag2", "roll3"], "columns: the lags in the given order, then the rolls."
    assert list(X.index) == list(y.index[3:]) and list(t.index) == list(X.index), "rows with an undefined feature are dropped; the target keeps the same index."
    assert np.allclose(X["lag1"], [6, 9, 8]) and np.allclose(X["lag2"], [7, 6, 9]), "lag j = the value j days earlier."
    assert np.allclose(X["roll3"], [6.0, 22 / 3, 23 / 3]), "roll3 = mean of the THREE values before today: (5+7+6)/3 for the row of day 4, not including day 4."
    assert np.allclose(t, [9, 8, 10]), "the target is the value of the day itself for the kept rows: y from position 3 onwards."


def features_frame(s):
    X, _ = lag_table(s, [1, 7, 14], [7, 28])
    return X.reindex(s.index)


def test_no_look_ahead_and_not_today():
    y = make_demand(n_days=700, seed=0)["sales"]
    full = features_frame(y)
    for t in (100, 300, 500):
        part = features_frame(y.iloc[: t + 1])
        assert np.allclose(full.iloc[t].to_numpy(float), part.iloc[t].to_numpy(float), equal_nan=True), f"row {t} changes when the future is cut off."
        y2 = y.copy()
        y2.iloc[t] = y2.iloc[t] * 3 + 50
        assert np.allclose(full.iloc[t].to_numpy(float), features_frame(y2).iloc[t].to_numpy(float), equal_nan=True), f"row {t} uses the value it is meant to predict: shift before rolling."


def test_shape_and_alignment():
    y = make_demand(n_days=300, seed=1)["sales"]
    X, t = lag_table(y, [1, 7, 14], [7, 28])
    assert len(X) == 300 - 28 and not X.isna().any().any(), "28 rows are lost: the longest history needed is 28 values (roll28)."
    assert np.allclose(t.to_numpy(), y.iloc[28:].to_numpy()), "the target must be the series from position 28 on, aligned with the feature rows."
    assert np.allclose(X["lag7"], y.shift(7).iloc[28:]), "lag7 of day t is the value of day t - 7."


def test_lag_zero_is_refused():
    y = pd.Series(np.arange(30.0), index=pd.date_range("2024-01-01", periods=30))
    with pytest.raises(ValueError):
        lag_table(y, [0, 1], [])
