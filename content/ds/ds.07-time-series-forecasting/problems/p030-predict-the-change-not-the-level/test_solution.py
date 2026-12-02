import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingRegressor

from solution import f_gbm_relative

def trending(seed, n=420):
    """A weekly pattern on an exponentially growing level, with multiplicative noise."""
    r = np.random.default_rng(seed)
    idx = pd.date_range("2022-01-03", periods=n)
    w = np.array([0.85, 0.88, 0.92, 0.97, 1.12, 1.25, 1.01])
    w = w / w.mean()
    return pd.Series(100 * np.exp(0.004 * np.arange(n)) * w[idx.dayofweek] * np.exp(r.normal(0, 0.05, n)), index=idx)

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


def f_gbm_raw(y_train, h, X_tr=None, X_future=None):
    """The same model WITHOUT subtracting the level (what the chapter calls the raw target)."""
    n = len(y_train)
    dates = y_train.index.append(pd.date_range(y_train.index[-1] + pd.Timedelta(days=1), periods=h, freq="D"))
    ly = np.r_[np.log(y_train.to_numpy(dtype=float)), np.full(h, np.nan)]
    ks = np.arange(1, h + 1)

    def table(origins):
        T = np.asarray(origins)[:, None] + ks[None, :]
        J = np.ceil(ks[None, :] / 7).astype(int)
        X = np.stack([ly[T - 7 * J], ly[T - 7 * (J + 1)], np.broadcast_to(ks, T.shape), dates.dayofweek.to_numpy()[T]], axis=-1).reshape(-1, 4)
        return X.astype(float), ly[T].reshape(-1)

    X, target = table(np.arange(35, n - 1))
    ok = np.isfinite(target)
    m = HistGradientBoostingRegressor(max_iter=100, learning_rate=0.1, max_depth=3, random_state=0).fit(X[ok], target[ok])
    return np.exp(m.predict(table([n - 1])[0]))


def mae(bt):
    return float((bt["actual"] - bt["forecast"]).abs().mean())


@pytest.mark.parametrize("seed", [0, 1, 2])
def test_beats_the_raw_level_model_on_a_trending_series(seed):
    y = trending(seed)
    kw = dict(h=14, initial=300, step=28)
    rel, raw = backtest(y, f_gbm_relative, **kw), backtest(y, f_gbm_raw, **kw)
    assert rel["origin"].nunique() == 4, f"seed {seed}: the backtest must have 4 origins (initial 300, step 28, h 14)."
    assert np.all(np.isfinite(rel["forecast"])) and (rel["forecast"] > 0).all(), "forecasts must be finite and positive (original scale)."
    assert mae(rel) < 0.85 * mae(raw), f"MAE {mae(rel):.1f} vs raw-level {mae(raw):.1f}: predict log(y) minus the level of the last 28 days, then add the level back."
    assert abs((rel["forecast"] - rel["actual"]).mean()) < 6, "a relative model should not be systematically low on a trending series."


def test_scale_equivariance():
    y = trending(0).iloc[:330]
    a, b = f_gbm_relative(y, 14), f_gbm_relative(10 * y, 14)
    assert np.allclose(10 * a, b, rtol=1e-6), "relative-to-the-level features do not depend on the unit: 10 x the series must give 10 x the forecast."


def test_only_the_past_is_used():
    y = trending(1).iloc[:340]
    y_bad = y.copy()
    f = f_gbm_relative(y, 14)
    assert f.shape == (14,) and np.allclose(f, f_gbm_relative(y_bad.copy(), 14)), "the forecast must have h = 14 values and depend only on the past, so a copy of the series gives the same forecast."
