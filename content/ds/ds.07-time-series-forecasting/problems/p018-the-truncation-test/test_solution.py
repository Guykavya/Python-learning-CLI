import numpy as np
import pandas as pd
import pytest

from solution import assert_no_lookahead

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


def good_features(s):
    return pd.DataFrame({"lag1": s.shift(1), "lag7": s.shift(7), "roll7_past": s.shift(1).rolling(7).mean()})


def leaky_features(s):
    f = good_features(s)
    f["roll7_centred"] = s.rolling(7, center=True).mean()
    f["next_day"] = s.shift(-1)
    f["global_scaled"] = (s - s.mean()) / s.std()
    return f


@pytest.fixture(scope="module")
def y():
    return make_demand(n_days=800, seed=0)["sales"]


def test_honest_features_pass(y):
    assert assert_no_lookahead(good_features, y) is None, "past-only features are the same on the full series and on the truncated one: return None."
    assert assert_no_lookahead(lambda s: good_features(s).assign(ewm=s.shift(1).ewm(span=7).mean()), y) is None, "a feature that uses only the past (shift(1) first) must also pass: the same function on the full and on the truncated series gives the same earlier rows."


def test_the_leaky_table_is_caught_and_named(y):
    with pytest.raises(AssertionError) as err:
        assert_no_lookahead(leaky_features, y)
    msg = str(err.value)
    for col in ("roll7_centred", "next_day", "global_scaled"):
        assert col in msg, f"the message must name the offending column {col!r}; got: {msg}"
    for ok in ("lag1", "lag7", "roll7_past"):
        assert ok not in msg, f"{ok!r} is honest and must not be named."
    assert "300" in msg, "the message must name the cut (the first cut, 300, already shows the leak)."


def test_each_leak_alone_the_cut_is_reported_and_the_documented_limit(y):
    cases = {
        "roll7_now": lambda s: good_features(s).assign(roll7_now=s.rolling(7).mean()),
        "lead": lambda s: good_features(s).assign(lead=s.shift(-3)),
        "expanding_scaled": lambda s: good_features(s).assign(expanding_scaled=(s - s.expanding().mean()) / s.expanding().std()),
    }
    with pytest.raises(AssertionError) as err:
        assert_no_lookahead(cases["lead"], y, cuts=(500, 300))
    assert "cut 500" in str(err.value) and "lead" in str(err.value), "cuts are checked in the given order; report the first one that fails, with its column."
    assert assert_no_lookahead(cases["expanding_scaled"], y) is None, "expanding statistics only use rows up to t: honest."
    assert assert_no_lookahead(cases["roll7_now"], y) is None, "(documented limit) a feature that uses TODAY's value is invisible to the truncation test: row t of the truncated table contains s[t] too."


def test_nan_equals_nan_and_cuts_are_respected(y):
    assert assert_no_lookahead(good_features, y, cuts=(3, 5)) is None, "the first rows hold NaN in both tables: two NaNs agree."
    only_late = lambda s: good_features(s).assign(late_leak=s.shift(-1).where(np.arange(len(s)) > 650))
    assert assert_no_lookahead(only_late, y, cuts=(300, 500)) is None, "the leak is only visible after row 650; cuts before it cannot see it."
    with pytest.raises(AssertionError):
        assert_no_lookahead(only_late, y, cuts=(300, 700))
