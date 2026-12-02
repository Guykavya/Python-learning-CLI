import numpy as np
import pandas as pd
import pytest

from solution import forecast_study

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

NAMES = ["mean", "naive", "seasonal naive", "drift", "seasonal average", "model"]
M = 7


def skill_ci(bt_model, bt_base, n_boot=4000, seed=0):
    err = lambda bt: (bt["actual"] - bt["forecast"]).abs().groupby(bt["origin"]).mean()
    em, eb = err(bt_model), err(bt_base)
    idx = np.random.default_rng(seed).integers(0, len(em), (n_boot, len(em)))
    boots = 1 - em.to_numpy()[idx].mean(axis=1) / eb.to_numpy()[idx].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return 1 - em.mean() / eb.mean(), lo, hi


def word(lo, hi):
    return "beats" if lo > 0 else ("worse" if hi < 0 else "no better")


@pytest.fixture(scope="module")
def data():
    d = make_demand(n_days=730, seed=0)
    return d["sales"], d[["promo", "holiday"]].astype(float)


@pytest.fixture(scope="module")
def study(data):
    y, X = data
    return forecast_study(y, X)


def test_structure_and_protocol(data, study):
    y, _ = data
    assert set(study) == {"protocol", "backtests", "summary", "ci", "verdict", "best_baseline", "ci_best", "verdict_best"}, "return the eight keys of the table in the statement."
    expected_origins = list(range(500, 730 - 14 + 1, 14))
    assert study["protocol"] == {"h": 14, "initial": 500, "step": 14, "origins": len(expected_origins)}, "protocol: h, initial, step and the number of origins."
    assert list(study["summary"].index) == NAMES and list(study["summary"].columns) == ["MAE", "MASE", "bias", "skill"], "summary: the six names in order; columns MAE, MASE, bias, skill."
    assert list(study["backtests"]) == NAMES, "backtests: a dict with the six model names in the given order."
    for name, bt in study["backtests"].items():
        assert list(bt["origin"].unique()) == [y.index[o - 1] for o in expected_origins], f"{name}: every model is scored on the SAME origins (range(initial, n - h + 1, step))."
        assert len(bt) == 14 * len(expected_origins) and list(bt.columns) == ["origin", "date", "horizon", "actual", "forecast"], "each model has h rows per origin and the five backtest columns."
    assert abs(study["summary"].loc["seasonal naive", "skill"]) < 1e-12, "the baseline has skill 0 against itself."


def test_baselines_are_the_textbook_ones(data, study):
    y, _ = data
    bt = study["backtests"]
    first = lambda name: bt[name].iloc[:14]["forecast"].to_numpy()
    assert np.allclose(first("mean"), y.iloc[:500].mean()), "mean: the average of the training data."
    assert np.allclose(first("naive"), y.iloc[499]), "naive: the last training value."
    assert np.allclose(first("seasonal naive"), np.tile(y.iloc[493:500].to_numpy(), 2)), "seasonal naive: the last 7 values, repeated."
    last4 = y.iloc[472:500].to_numpy().reshape(4, 7).mean(0)
    assert np.allclose(first("seasonal average"), np.tile(last4, 2)), "seasonal average: the mean of the same weekday over the last 4 weeks."
    slope = (y.iloc[499] - y.iloc[0]) / 499
    assert np.allclose(first("drift"), y.iloc[499] + slope * np.arange(1, 15)), "drift: last value + k * (last - first) / (n - 1)."
    assert not any(np.allclose(first("model"), first(n)) for n in NAMES[:-1]), "the 'model' must be a real model, not a copy of a baseline."
    assert np.all(np.isfinite(bt["model"]["forecast"])) and (bt["model"]["forecast"] > 0).all(), "the model forecasts must be finite and positive."


def test_mase_scale_uses_only_the_first_initial_days(data, study):
    y, X = data
    scale = np.mean(np.abs(y.to_numpy()[M:500] - y.to_numpy()[:500 - M]))
    s = study["summary"]
    assert np.allclose(s["MAE"] / s["MASE"], scale), "MASE = MAE / mean(|y[7:initial] - y[:initial-7]|): the scale of the training period only."
    for name in NAMES:
        e = study["backtests"][name]["actual"] - study["backtests"][name]["forecast"]
        assert abs(s.loc[name, "MAE"] - e.abs().mean()) < 1e-9 and abs(s.loc[name, "bias"] - (-e.mean())) < 1e-9, f"{name}: MAE is the mean absolute error, bias = mean(forecast - actual)."


def test_verdicts_agree_with_their_intervals(study):
    bts = study["backtests"]
    point, lo, hi = study["ci"]
    ref = skill_ci(bts["model"], bts["seasonal naive"])
    assert np.allclose([point, lo, hi], ref, atol=1e-9), "ci: the origin bootstrap of p016 (n_boot=4000, seed=0) of the model against seasonal naive."
    assert study["verdict"] == word(lo, hi), "verdict: beats if lo > 0, worse if hi < 0, otherwise no better."
    assert abs(study["summary"].loc["model", "skill"] - point) < 1e-9, "the skill in the summary must equal the point estimate of the confidence interval."
    best = min(["mean", "naive", "seasonal naive", "drift", "seasonal average"], key=lambda n: study["summary"].loc[n, "MAE"])
    assert study["best_baseline"] == best, "the best baseline is the one with the lowest MAE (here it is not always seasonal naive)."
    ref_best = skill_ci(bts["model"], bts[best])
    assert np.allclose(study["ci_best"], ref_best, atol=1e-9) and study["verdict_best"] == word(ref_best[1], ref_best[2]), "ci_best and verdict_best: the same bootstrap and the same verdict rule, against the best baseline."


def test_no_forecaster_sees_the_future(data):
    y, X = data
    seen = []

    def spy(y_train, h, X_tr=None, X_future=None):
        seen.append((y_train.index[-1], len(y_train), X_tr.index[-1], X_future.index[0], len(X_future)))
        return np.full(h, y_train.iloc[-1])

    res = forecast_study(y, X, model=spy, step=28)
    origins = list(res["backtests"]["model"]["origin"].unique())
    assert len(seen) == len(origins) == 8, "one call per origin: 500, 528, ..., 696."
    for (last, n, x_last, x_first, nx), origin in zip(seen, origins):
        assert last == origin and x_last == origin, "the training data and the covariates must end at the origin."
        assert x_first == origin + pd.Timedelta(days=1) and nx == 14, "X_future = the 14 target days, starting the day after the origin."
        assert n == (y.index.get_loc(origin) + 1), "an expanding window: all data up to the origin."


def test_corrupting_the_future_changes_nothing_earlier(data):
    y, X = data
    y_bad = y.copy()
    y_bad.iloc[600:] = 1e6
    a, b = forecast_study(y, X, step=28), forecast_study(y_bad, X, step=28)
    cut = y.index[599]
    for name in NAMES:
        ea, eb = a["backtests"][name], b["backtests"][name]
        ea, eb = ea[ea["origin"] <= cut], eb[eb["origin"] <= cut]
        assert len(ea) > 0 and np.allclose(ea["forecast"], eb["forecast"]), f"{name}: forecasts made before day 600 changed when the data after day 600 were destroyed: something looks into the future."
    sa, sb = a["summary"], b["summary"]
    assert np.allclose(sa["MAE"] / sa["MASE"], sb["MAE"] / sb["MASE"]), "the MASE scale must not depend on data after the first `initial` days."


def test_reproducible_and_a_second_store():
    d = make_demand(n_days=620, seed=3, start="2022-03-01")
    y, X = d["sales"], d[["promo", "holiday"]].astype(float)
    a = forecast_study(y, X, initial=420, step=14)
    b = forecast_study(y, X, initial=420, step=14)
    assert a["protocol"]["origins"] == len(range(420, 620 - 14 + 1, 14)) and a["verdict"] in {"beats", "worse", "no better"}, "a second store must also work: the origins follow the given initial and step, and the verdict is one of the three words."
    pd.testing.assert_frame_equal(a["summary"], b["summary"])
    assert a["ci"] == b["ci"] and a["verdict"] == b["verdict"], "the same input must give the same report (seeded bootstrap)."
