import numpy as np
import pandas as pd
import pytest

from solution import backtest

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


def last_value(y_train, h, X_tr=None, X_future=None):
    return np.full(h, y_train.iloc[-1])


def test_shape_columns_and_values():
    y = make_demand(n_days=300, seed=0)["sales"]
    bt = backtest(y, last_value, h=7, initial=100, step=20)
    origins = list(range(100, 300 - 7 + 1, 20))
    assert list(bt.columns) == ["origin", "date", "horizon", "actual", "forecast"], "columns: origin, date, horizon, actual, forecast."
    assert len(bt) == 7 * len(origins), "h rows per origin."
    first = bt.iloc[:7]
    assert (first["origin"] == y.index[99]).all(), "origin = the date of the LAST training observation."
    assert list(first["date"]) == list(y.index[100:107]) and list(first["horizon"]) == list(range(1, 8)), "the dates are the h days after the origin and horizon counts 1..h."
    assert np.allclose(first["actual"], y.iloc[100:107]) and np.allclose(first["forecast"], y.iloc[99]), "forecast = what the forecaster returned (here the last value, 99)."
    assert bt["forecast"].dtype == float, "actuals are the true values after the origin and the forecast column must be a float column."


def test_forecaster_never_sees_the_future():
    y = make_demand(n_days=300, seed=0)["sales"]
    seen = []

    def spy(y_train, h, X_tr=None, X_future=None):
        seen.append((y_train.index[0], y_train.index[-1], len(y_train)))
        return np.full(h, 0.0)

    bt = backtest(y, spy, h=14, initial=100, step=14)
    firsts = bt.groupby("origin")["date"].min().tolist()
    for (start, last, n), origin, first_target in zip(seen, bt["origin"].unique(), firsts):
        assert last == origin and last < first_target, "the training data must end at the origin, strictly before the first target date."
        assert start == y.index[0], "an expanding window starts at the beginning."


def test_sliding_window():
    y = make_demand(n_days=300, seed=0)["sales"]
    lengths = []
    backtest(y, lambda y_train, h, X_tr=None, X_future=None: (lengths.append(len(y_train)), np.zeros(h))[1], h=14, initial=100, step=50, window=80)
    assert lengths == [80, 80, 80, 80], "a sliding window gives the forecaster only the last `window` observations."
    lengths.clear()
    backtest(y, lambda y_train, h, X_tr=None, X_future=None: (lengths.append(len(y_train)), np.zeros(h))[1], h=14, initial=60, step=50, window=80)
    assert lengths[0] == 60, "when fewer than `window` observations exist, use all of them."


def test_covariates_are_cut_at_the_origin():
    d = make_demand(n_days=300, seed=0)
    y, X = d["sales"], d[["promo", "holiday"]].astype(float)
    calls = []

    def spy(y_train, h, X_tr=None, X_future=None):
        calls.append((X_tr.index[-1] == y_train.index[-1], len(X_tr) == len(y_train), X_future.index[0] - y_train.index[-1], len(X_future)))
        return np.zeros(h)

    backtest(y, spy, h=14, initial=100, step=30, X=X)
    assert calls and all(a and b for a, b, _, _ in calls), "X_tr must cover exactly the same dates as y_train."
    assert all(gap == pd.Timedelta(days=1) and n == 14 for _, _, gap, n in calls), "X_future = the h target days: it starts the day after the origin and has h rows."


def test_changing_the_future_does_not_change_earlier_forecasts():
    y = make_demand(n_days=300, seed=0)["sales"]
    y_bad = y.copy()
    y_bad.iloc[200:] = 1e6
    a, b = backtest(y, last_value, h=14, initial=100, step=14), backtest(y_bad, last_value, h=14, initial=100, step=14)
    early = a["date"] < y.index[200]
    assert early.sum() > 0 and np.allclose(a.loc[early, "forecast"], b.loc[b["date"] < y.index[200], "forecast"]), "forecasts for targets before day 200 must not depend on what happens after day 200."
    late = a["origin"] >= y.index[199]
    assert not np.allclose(a.loc[late, "forecast"], b.loc[late, "forecast"]), "(sanity) origins after the change do see it."


def test_wrong_length_raises():
    y = make_demand(n_days=200, seed=0)["sales"]
    with pytest.raises(ValueError):
        backtest(y, lambda y_train, h, X_tr=None, X_future=None: np.zeros(h + 1), h=14, initial=100, step=14)
