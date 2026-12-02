import math

import numpy as np
from scipy import stats

from solution import analyse

import hashlib

import numpy as np
import pandas as pd


def bucket(user_id, salt, n_buckets=1000):
    h = hashlib.sha256(f"{salt}:{user_id}".encode()).hexdigest()
    return int(h[:12], 16) % n_buckets


def simulate(n=60_000, seed=21, effect_scale=1.0, latency=30.0, drop_web=0.0, dup=0.0):
    """A checkout redesign. Effect: +1.5 pts on iOS, +1.2 on Android, 0 on web (stronger in week 1); the new page is `latency` ms slower.
    drop_web: share of TREATED web users lost by a logging bug (an SRM); dup: share of rows logged twice."""
    r = np.random.default_rng(seed)
    uid = np.arange(n)
    arm = np.array([bucket(u, f"checkout-{seed}") < 500 for u in uid])                     # True = treatment, 50/50
    platform = r.choice(["ios", "android", "web"], n, p=[.35, .35, .30])
    pre_spend = r.lognormal(3.0, 1.0, n)                                                   # spend in the 30 days BEFORE the experiment
    week = r.integers(1, 5, n)
    base = 0.05 + 0.06 * (np.log(pre_spend) - 3.0) / 3 + np.where(platform == "web", -0.01, 0.0)
    effect = np.select([platform == "ios", platform == "android"], [0.015, 0.012], 0.0) * np.where(week == 1, 1.5, np.where(week == 2, 1.1, 0.8)) * effect_scale
    p = np.clip(base + 0.05 + effect * arm, 0.001, 0.99)
    df = pd.DataFrame({"user": uid, "arm": arm.astype(int), "platform": platform, "pre_spend": pre_spend, "week": week,
                       "converted": (r.random(n) < p).astype(int), "latency_ms": r.gamma(9, 22, n) + latency * arm})
    if drop_web:
        df = df[~((df.arm == 1) & (df.platform == "web") & (r.random(n) < drop_web))]
    if dup:
        df = pd.concat([df, df.sample(frac=dup, random_state=seed)], ignore_index=True)
    return df


def expected(df):
    d = df.drop_duplicates("user", keep="first")
    c, t = d[d.arm == 0]["converted"], d[d.arm == 1]["converted"]
    p_c, p_t = c.mean(), t.mean()
    pooled = (c.sum() + t.sum()) / (len(c) + len(t))
    z = (p_t - p_c) / math.sqrt(pooled * (1 - pooled) * (1 / len(c) + 1 / len(t)))
    return len(c), len(t), p_t - p_c, 2 * stats.norm.sf(abs(z))


def test_duplicates_are_counted_once():
    df = simulate(seed=21, dup=0.02)
    out = analyse(df)
    n_c, n_t, lift, p = expected(df)
    assert out["status"] == "ok", "a 2% duplication is a data-quality problem to fix, not a reason to refuse."
    assert out["duplicates_removed"] == len(df) - df["user"].nunique() == 1200, "drop duplicated users (keep the first row)."
    assert out["n_control"] == n_c and out["n_treatment"] == n_t, "the counts are users, not rows."
    assert abs(out["lift"] - lift) < 1e-12 and abs(out["p_value"] - p) < 1e-9, "after removing duplicate users, lift and p-value must be computed on the clean data."


def test_a_clean_experiment_is_reported_with_its_interval():
    df = simulate(seed=23)
    out = analyse(df)
    assert out["status"] == "ok" and out["duplicates_removed"] == 0 and out["srm_p"] > 0.001, "a clean experiment must pass with status ok, no duplicates removed and a healthy sample-ratio p-value."
    d = df.drop_duplicates("user")
    c, t = d[d.arm == 0]["converted"], d[d.arm == 1]["converted"]
    se = math.sqrt(c.mean() * (1 - c.mean()) / len(c) + t.mean() * (1 - t.mean()) / len(t))
    assert abs((out["ci_high"] - out["ci_low"]) / 2 - 1.96 * se) < 1e-9 and abs((out["ci_high"] + out["ci_low"]) / 2 - out["lift"]) < 1e-12, "the 95% interval is lift -/+ 1.96 * the UNPOOLED standard error."
    assert out["ci_low"] > 0 and out["p_value"] < 0.05, "seed 23 has a real effect that this test detects."


def test_a_sample_ratio_mismatch_blocks_the_lift():
    df = simulate(seed=21, drop_web=0.25)
    out = analyse(df)
    assert out["status"] == "refused", "p < 0.001 on the arm counts: do not report any lift."
    assert "sample ratio mismatch" in out["reason"].lower(), "say why."
    assert out["srm_p"] < 1e-10 and "lift" not in out and "p_value" not in out, "no lift, no p-value: they would be artefacts."


def test_the_planned_share_is_a_parameter():
    df = simulate(seed=21)
    assert analyse(df, planned_share=0.5)["status"] == "ok", "the planned share is a parameter: with a 50/50 plan this data must be accepted as ok."
    assert analyse(df, planned_share=0.8)["status"] == "refused", "against a planned 80/20 split a 50/50 outcome is a mismatch."
