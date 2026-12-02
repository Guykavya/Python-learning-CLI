## Approach

A harness is a set of promises written as code: the origins are the same for every model, the training data end at the origin, the covariates are cut with it, the MASE scale is computed from the first `initial` days only, the verdict is read from a seeded interval, and a result can be
reproduced. Each promise has a test, and the **corruption test** is the strongest one: if destroying the data after a date changes an earlier forecast, something looks into the future.

## Code

```python
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing

M = 7


# ---------- baselines: f(y_train, h, X_tr=None, X_future=None) -> array of h numbers ----------
def mean_fc(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(np.mean(y_train)))


def naive_fc(y_train, h, X_tr=None, X_future=None):
    return np.full(h, float(y_train.iloc[-1]))


def snaive_fc(y_train, h, X_tr=None, X_future=None):
    last = y_train.to_numpy(dtype=float)[-M:]
    return np.array([last[k % M] for k in range(h)])


def drift_fc(y_train, h, X_tr=None, X_future=None):
    y = y_train.to_numpy(dtype=float)
    return y[-1] + (y[-1] - y[0]) / (len(y) - 1) * np.arange(1, h + 1)


def savg_fc(y_train, h, X_tr=None, X_future=None, weeks=4):
    profile = y_train.to_numpy(dtype=float)[-M * weeks:].reshape(weeks, M).mean(axis=0)
    return np.array([profile[k % M] for k in range(h)])


def hw_fc(y_train, h, X_tr=None, X_future=None):
    fit = ExponentialSmoothing(np.log(y_train), trend="add", damped_trend=True, seasonal="add",
                               seasonal_periods=M, initialization_method="estimated").fit()
    return np.exp(np.asarray(fit.forecast(h), dtype=float))


BASELINES = {"mean": mean_fc, "naive": naive_fc, "seasonal naive": snaive_fc, "drift": drift_fc, "seasonal average": savg_fc}


# ---------- the harness ----------
def _backtest(y, forecaster, h, initial, step, X):
    rows = []
    for o in range(initial, len(y) - h + 1, step):
        y_train = y.iloc[:o]
        X_tr = None if X is None else X.iloc[:o]
        X_future = None if X is None else X.iloc[o:o + h]
        fc = np.asarray(forecaster(y_train, h, X_tr=X_tr, X_future=X_future), dtype=float)
        if fc.shape != (h,):
            raise ValueError(f"forecaster returned {fc.shape}, expected ({h},)")
        for k in range(h):
            rows.append((y.index[o - 1], y.index[o + k], k + 1, float(y.iloc[o + k]), fc[k]))
    return pd.DataFrame(rows, columns=["origin", "date", "horizon", "actual", "forecast"])


def _origin_errors(bt):
    return (bt["actual"] - bt["forecast"]).abs().groupby(bt["origin"]).mean()


def _skill_ci(bt_model, bt_base, n_boot=4000, seed=0):
    em, eb = _origin_errors(bt_model), _origin_errors(bt_base)
    idx = np.random.default_rng(seed).integers(0, len(em), (n_boot, len(em)))
    boots = 1 - em.to_numpy()[idx].mean(axis=1) / eb.to_numpy()[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return float(1 - em.mean() / eb.mean()), float(lo), float(hi)


def _word(lo, hi):
    return "beats" if lo > 0 else ("worse" if hi < 0 else "no better")


def forecast_study(y, X=None, model=None, h=14, initial=500, step=14):
    forecasters = {**BASELINES, "model": model if model is not None else hw_fc}
    backtests = {name: _backtest(y, fn, h, initial, step, X) for name, fn in forecasters.items()}
    values = y.to_numpy(dtype=float)
    scale = float(np.mean(np.abs(values[M:initial] - values[:initial - M])))
    base_mae = float((backtests["seasonal naive"]["actual"] - backtests["seasonal naive"]["forecast"]).abs().mean())
    rows = []
    for name, bt in backtests.items():
        e = bt["actual"] - bt["forecast"]
        rows.append((name, float(e.abs().mean()), float(e.abs().mean() / scale), float((bt["forecast"] - bt["actual"]).mean()),
                     float(1 - e.abs().mean() / base_mae)))
    summary = pd.DataFrame(rows, columns=["name", "MAE", "MASE", "bias", "skill"]).set_index("name")
    best = min(BASELINES, key=lambda n: summary.loc[n, "MAE"])
    ci = _skill_ci(backtests["model"], backtests["seasonal naive"])
    ci_best = _skill_ci(backtests["model"], backtests[best])
    return {
        "protocol": {"h": h, "initial": initial, "step": step, "origins": int(backtests["naive"]["origin"].nunique())},
        "backtests": backtests,
        "summary": summary,
        "ci": ci,
        "verdict": _word(ci[1], ci[2]),
        "best_baseline": best,
        "ci_best": ci_best,
        "verdict_best": _word(ci_best[1], ci_best[2]),
    }
```

## Cost

Six backtests; with Holt-Winters as the default model about 2 seconds for 16 origins.

## Another way

The chapter's `forecast_lab` also writes the protocol and the environment into an audit record, reports the error by horizon and by origin, compares with the **best** baseline (as `"ci_best"` does here) and is run on a second store. The extensions: add the direct gradient-boosting model of section 9, intervals with a coverage column, a
combination forecaster, a sliding-window option, and a run over twenty generated stores to see how often each model beats the best baseline.
