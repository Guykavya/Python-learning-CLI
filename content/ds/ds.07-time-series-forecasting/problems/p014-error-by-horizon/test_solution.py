import numpy as np
import pandas as pd
import pytest

from solution import by_horizon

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


def frame(actual, forecast, horizon):
    n = len(actual)
    return pd.DataFrame({"origin": pd.Timestamp("2024-01-01"), "date": pd.date_range("2024-01-02", periods=n), "horizon": horizon, "actual": actual, "forecast": forecast})


def test_example():
    bt = frame([10.0] * 4, [9.0, 8.0, 12.0, 13.0], [1, 2, 1, 2])
    out = by_horizon({"naive": bt}, ["naive"])
    assert list(out.index) == [1, 2] and list(out.columns) == ["naive"], "index = horizon, columns = the names."
    assert np.allclose(out["naive"], [1.5, 2.5]), "the mean of |actual - forecast| over the rows with that horizon."


def test_order_of_columns_and_several_models():
    a = frame([10.0, 10.0], [8.0, 11.0], [1, 2])
    b = frame([10.0, 10.0], [10.0, 10.0], [1, 2])
    out = by_horizon({"a": a, "b": b, "c": b}, ["b", "a"])
    assert list(out.columns) == ["b", "a"], "columns follow `names`."
    assert np.allclose(out["b"], [0, 0]) and np.allclose(out["a"], [2, 1]), "each column holds the mean absolute error per horizon: model a is wrong by 2 at horizon 1 and by 1 at horizon 2, model b by 0."


def test_unknown_name():
    with pytest.raises(ValueError):
        by_horizon({"a": frame([1.0], [1.0], [1])}, ["zzz"])


def test_naive_error_grows_on_a_random_walk():
    r = np.random.default_rng(0)
    y = pd.Series(np.cumsum(r.normal(size=900)) + 100, index=pd.date_range("2020-01-01", periods=900))
    naive = lambda y_train, h, X_tr=None, X_future=None: np.full(h, y_train.iloc[-1])
    bt = backtest(y, naive, h=14, initial=200, step=7)
    out = by_horizon({"naive": bt}, ["naive"])
    mae = out["naive"].to_numpy()
    assert len(mae) == 14 and mae[-1] > 2.5 * mae[0], "on a random walk the naive error grows like the square root of the horizon: step 14 is about 3.7 times step 1."
    assert np.corrcoef(np.arange(14), mae)[0, 1] > 0.95, "the error should grow steadily with the horizon."
