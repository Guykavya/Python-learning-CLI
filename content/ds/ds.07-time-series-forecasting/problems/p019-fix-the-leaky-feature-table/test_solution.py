import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import HistGradientBoostingRegressor

from solution import make_features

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

COLS = ["lag1", "lag7", "roll7", "smooth", "growth", "z"]


def honest(s):
    lag1 = s.shift(1)
    return pd.DataFrame({"lag1": lag1, "lag7": s.shift(7), "roll7": s.shift(1).rolling(7).mean(), "smooth": s.shift(1).rolling(5).mean(),
                         "growth": s.pct_change().shift(1), "z": (lag1 - lag1.expanding().mean()) / lag1.expanding().std()})


def leaky(s):
    return pd.DataFrame({"lag1": s.shift(1), "lag7": s.shift(7), "roll7": s.rolling(7).mean(), "smooth": s.rolling(5, center=True).mean(),
                         "growth": s.pct_change().shift(-1), "z": (s.shift(1) - s.mean()) / s.std()})


def truncation(make_features, series, cuts):
    full = make_features(series)
    bad = []
    for t in cuts:
        part = make_features(series.iloc[: t + 1])
        diff = ~np.isclose(full.iloc[t].to_numpy(float), part.iloc[t].to_numpy(float), atol=1e-9, equal_nan=True)
        bad += [c for c, d in zip(part.columns, diff) if d]
    return sorted(set(bad))


def moves_with_today(make_features, series, cuts):
    full = make_features(series)
    bad = []
    for t in cuts:
        altered = series.copy()
        altered.iloc[t] = altered.iloc[t] * 3 + 100
        diff = ~np.isclose(full.iloc[t].to_numpy(float), make_features(altered).iloc[t].to_numpy(float), atol=1e-9, equal_nan=True)
        bad += [c for c, d in zip(full.columns, diff) if d]
    return sorted(set(bad))


def holdout_mae(F, s, cut=800):
    X = F.assign(dow=s.index.dayofweek).iloc[10:]
    t = s.iloc[10:]
    m = HistGradientBoostingRegressor(max_iter=100, learning_rate=0.1, max_depth=3, random_state=0).fit(X.iloc[:cut - 10], t.iloc[:cut - 10])
    return float(np.mean(np.abs(m.predict(X.iloc[cut - 10:]) - t.iloc[cut - 10:])))


@pytest.fixture(scope="module")
def s():
    return make_demand(n_days=1095, seed=0)["sales"]


def test_no_look_ahead(s):
    F = make_features(s)
    assert list(F.columns) == COLS and len(F) == len(s) and F.index.equals(s.index), "keep the six columns, in this order, on the same index."
    bad = truncation(make_features, s, (300, 500, 700, 900))
    assert bad == [], f"these columns still look ahead: {bad}. Shift first, then roll; use expanding statistics, not whole-series ones."
    today = moves_with_today(make_features, s, (300, 500, 700, 900))
    assert today == [], f"these columns change when today's own value s[t] changes: {today}. Row t predicts s[t], so it may only use s[t-1] and earlier (shift before you roll)."


def test_each_column_still_means_what_it_should(s):
    F, H = make_features(s), honest(s)
    for c in COLS:
        a, b = F[c].iloc[60:].to_numpy(float), H[c].iloc[60:].to_numpy(float)
        ok = np.isfinite(a) & np.isfinite(b)
        assert ok.mean() > 0.95, f"{c}: far too many NaN after the first 60 rows."
        assert np.corrcoef(a[ok], b[ok])[0, 1] > 0.9, f"{c}: no longer means what the table says (correlation with the honest definition is too low)."


def test_the_holdout_error_is_honest(s):
    mine, ref, bad = holdout_mae(make_features(s), s), holdout_mae(honest(s), s), holdout_mae(leaky(s), s)
    assert mine >= 1.25 * bad, f"holdout MAE {mine:.1f} is too good to be true (the leaky table gives {bad:.1f}, an honest one about {ref:.1f}): some information from the future is still in."
    assert abs(mine / ref - 1) <= 0.15, f"holdout MAE {mine:.1f} vs honest reference {ref:.1f}: keep the information that IS available (do not just delete or zero a column)."
