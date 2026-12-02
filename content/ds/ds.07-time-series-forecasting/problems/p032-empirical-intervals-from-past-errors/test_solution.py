import numpy as np
import pandas as pd
import pytest

from solution import empirical_interval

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


def stationary(seed, n=3000):
    r = np.random.default_rng(seed)
    idx = pd.date_range("2020-01-01", periods=n)
    w = np.array([0.85, 0.88, 0.92, 0.97, 1.12, 1.25, 1.01])
    return pd.Series(100 * w[idx.dayofweek] * np.exp(r.normal(0, 0.1, n)), index=idx)


def frame(actual, forecast, horizon):
    return pd.DataFrame({"origin": pd.Timestamp("2024-01-01"), "date": pd.date_range("2024-01-02", periods=len(actual)),
                         "horizon": horizon, "actual": actual, "forecast": forecast})


def test_small_example_by_hand():
    cal = frame([90.0, 100, 110, 120, 80], [100.0] * 5, [1] * 5)
    new = frame([55.0], [50.0], [1])
    lo, hi = empirical_interval(cal, new, level=0.6)
    logs = np.log(np.array([90, 100, 110, 120, 80]) / 100)
    assert np.allclose(lo, 50 * np.exp(np.quantile(logs, 0.2))) and np.allclose(hi, 50 * np.exp(np.quantile(logs, 0.8))), "lo/hi = forecast * exp(quantile of log(actual/forecast) at (1-level)/2 and 1-(1-level)/2), per horizon."
    assert lo[0] < 50 < hi[0], "the interval must contain the point forecast: low below it and high above it."


def test_horizons_are_treated_separately():
    cal = pd.concat([frame([100.0, 100.0, 100.0], [100.0, 100.0, 100.0], [1, 1, 1]), frame([50.0, 100.0, 200.0], [100.0] * 3, [2, 2, 2])], ignore_index=True)
    new = frame([0.0, 0.0], [100.0, 100.0], [1, 2])
    lo, hi = empirical_interval(cal, new, level=0.5)
    assert np.allclose([lo[0], hi[0]], [100, 100]), "at horizon 1 the past errors are all 0: a zero-width interval."
    assert hi[1] - lo[1] > 50, "at horizon 2 the past errors are large: a wide interval. Use the quantiles of the SAME horizon."


@pytest.mark.parametrize("seed", [0, 1, 2])
@pytest.mark.parametrize("level", [0.8, 0.9])
def test_coverage_on_later_origins(seed, level):
    y = stationary(seed)
    bt = backtest(y, snaive, h=14, initial=100, step=14)
    origins = sorted(bt["origin"].unique())
    half = origins[len(origins) // 2]
    cal, new = bt[bt["origin"] < half], bt[bt["origin"] >= half]
    lo, hi = empirical_interval(cal, new, level)
    assert len(lo) == len(hi) == len(new) and np.all(lo < hi) and np.all(lo > 0), "arrays aligned with the rows of bt_new, positive, lo below hi."
    cov = float(np.mean((new["actual"].to_numpy() >= lo) & (new["actual"].to_numpy() <= hi)))
    assert abs(cov - level) < 0.05, f"nominal {level}, coverage on the later origins {cov:.3f}."


def test_errors():
    cal, new = frame([1.0, 2.0], [1.0, 2.0], [1, 1]), frame([1.0], [1.0], [1])
    for bad in (0, 1, -0.2, 1.5):
        with pytest.raises(ValueError):
            empirical_interval(cal, new, bad)
    with pytest.raises(ValueError):
        empirical_interval(cal, frame([1.0], [1.0], [3]), 0.8)
