import math

import numpy as np
from scipy import stats

from solution import winsorised_welch

def welch(y_c, y_t, alpha=0.05):
    y_c, y_t = np.asarray(y_c, dtype=float), np.asarray(y_t, dtype=float)
    n_c, n_t = len(y_c), len(y_t)
    v_c, v_t = y_c.var(ddof=1) / n_c, y_t.var(ddof=1) / n_t
    diff = float(y_t.mean() - y_c.mean())
    se = math.sqrt(v_c + v_t)
    df = (v_c + v_t) ** 2 / (v_c ** 2 / (n_c - 1) + v_t ** 2 / (n_t - 1))
    half = stats.t.ppf(1 - alpha / 2, df) * se
    return {"diff": diff, "se": se, "t": diff / se, "df": float(df), "p_value": float(2 * stats.t.sf(abs(diff / se), df)), "ci_low": diff - half, "ci_high": diff + half}


def revenue(n, lift, r):
    buys = r.random(n) < 0.08
    return buys * np.exp(r.normal(3.0, 1.1, n)) * (1 + lift)


def data():
    r = np.random.default_rng(5)
    return revenue(30_000, 0.0, r), revenue(30_000, 0.05, r)


def test_the_cap_is_the_pooled_quantile():
    yc, yt = data()
    out = winsorised_welch(yc, yt, q=0.995)
    assert abs(out["cap"] - np.quantile(np.r_[yc, yt], 0.995)) < 1e-9, "one cap for both arms: the q-quantile of the POOLED values."
    manual = welch(np.minimum(yc, out["cap"]), np.minimum(yt, out["cap"]))
    for k in ("diff", "se", "p_value", "ci_low", "ci_high"):
        assert abs(out[k] - manual[k]) < 1e-9, f"{k}: Welch on the capped values."


def test_a_narrower_interval_than_the_plain_comparison():
    yc, yt = data()
    plain, capped = welch(yc, yt), winsorised_welch(yc, yt)
    assert capped["se"] < 0.8 * plain["se"], f"capped se {capped['se']:.3f} against {plain['se']:.3f}: capping the whales must cut the noise clearly."
    assert capped["ci_high"] - capped["ci_low"] < plain["ci_high"] - plain["ci_low"], "the width of the capped interval must be smaller than the plain one: did you apply the cap to the outcomes before the Welch test?"


def test_pooled_not_per_arm():
    r = np.random.default_rng(8)
    yc = r.exponential(10, 5000)
    yt = r.exponential(30, 5000)                       # a very different arm: per-arm caps would differ a lot
    out = winsorised_welch(yc, yt, q=0.99)
    assert abs(out["cap"] - np.quantile(np.r_[yc, yt], 0.99)) < 1e-9, "the cap is one quantile of the two arms pooled together, not one cap per arm."
    assert abs(out["cap"] - np.quantile(yt, 0.99)) > 1.0 and abs(out["cap"] - np.quantile(yc, 0.99)) > 1.0, "(sanity) a per-arm cap would give a different number."


def test_q_one_means_no_capping():
    yc, yt = data()
    plain, same = welch(yc, yt), winsorised_welch(yc, yt, q=1.0)
    assert abs(plain["diff"] - same["diff"]) < 1e-9 and abs(plain["se"] - same["se"]) < 1e-9, "q = 1.0 caps at the maximum: nothing changes."
