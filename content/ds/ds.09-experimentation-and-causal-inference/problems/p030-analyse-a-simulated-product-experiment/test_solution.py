import math

import numpy as np
import pandas as pd
import pytest
from scipy import stats
from statsmodels.stats.multitest import multipletests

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

PLAN = {"planned_share": 0.5, "margin_ms": 50.0}


def test_a_real_effect_is_shipped_and_the_memo_has_every_part():
    for seed in (21, 23):
        m = analyse(simulate(seed=seed), PLAN)
        assert list(m) == ["trust", "primary", "adjusted", "guardrail", "segments", "decision"], "the memo follows the order of the analysis."
        assert m["decision"].startswith("SHIP"), f"seed {seed}: a real effect with a healthy experiment should be shipped, got {m['decision']!r}."
        assert m["trust"]["srm_ok"] and m["trust"]["balanced"] and m["trust"]["duplicates_removed"] == 0, "the trust section must report srm_ok, balanced and the duplicates removed (0 for clean data)."
        assert set(m["trust"]["balance"]) == {"log_pre_spend", "ios", "web", "android"} and all(abs(v) < 0.1 for v in m["trust"]["balance"].values()), "balance must have one entry per covariate (log_pre_spend, ios, web, android), each a small standardised difference below 0.1 in a randomised test."
        assert m["primary"]["ci_low"] > 0 and m["adjusted"]["ci_low"] > 0 and abs(m["adjusted"]["effect"] - m["primary"]["lift"]) < 0.004, "in a real-effect experiment both the plain and the adjusted interval must lie above 0, and the adjusted effect should stay close to the plain lift."
        assert m["guardrail"]["ok"] and 25 < m["guardrail"]["increase"] < 35 and m["guardrail"]["upper"] < 50, "the new page is 30 ms slower: inside the 50 ms tolerance."


def test_the_primary_numbers_equal_a_direct_calculation():
    df = simulate(seed=21)
    m = analyse(df, PLAN)
    c, t = df[df.arm == 0]["converted"], df[df.arm == 1]["converted"]
    pc, pt = c.mean(), t.mean()
    pooled = (c.sum() + t.sum()) / (len(c) + len(t))
    z = (pt - pc) / math.sqrt(pooled * (1 - pooled) * (1 / len(c) + 1 / len(t)))
    se = math.sqrt(pc * (1 - pc) / len(c) + pt * (1 - pt) / len(t))
    assert abs(m["primary"]["lift"] - (pt - pc)) < 1e-12 and abs(m["primary"]["p_value"] - 2 * stats.norm.sf(abs(z))) < 1e-9, "primary lift is treatment rate minus control rate, and the p-value is the two-sided test with the pooled standard error."
    assert abs(m["primary"]["ci_low"] - (pt - pc - 1.959964 * se)) < 1e-5 and abs(m["primary"]["ci_high"] - (pt - pc + 1.959964 * se)) < 1e-5, "unpooled 95% interval (p003)."
    lc, lt = df[df.arm == 0]["latency_ms"].to_numpy(), df[df.arm == 1]["latency_ms"].to_numpy()
    ref = stats.ttest_ind(lt, lc, equal_var=False).confidence_interval(0.90)
    assert abs(m["guardrail"]["upper"] - ref.high) < 1e-6 and abs(m["guardrail"]["increase"] - (lt.mean() - lc.mean())) < 1e-9, "the guardrail uses a 90% Welch interval: its upper end is a one-sided 95% bound."


def test_the_segments_are_holm_corrected():
    m = analyse(simulate(seed=21), PLAN)
    segs = {s["segment"]: s for s in m["segments"]}
    assert [s["segment"] for s in m["segments"]] == ["android", "ios", "web"], "alphabetical order."
    ref = multipletests([s["p_value"] for s in m["segments"]], method="holm")[1]
    assert np.allclose([s["p_holm"] for s in m["segments"]], ref, atol=1e-12), "p_holm = the Holm-adjusted p-values over the three platforms."
    assert segs["ios"]["significant"] and segs["android"]["significant"] and not segs["web"]["significant"], "the planted effects: +1.5 points on iOS, +1.2 on Android, none on web."
    assert sum(s["users"] for s in m["segments"]) == 60_000, "the segments must cover every user exactly once: the segment user counts must add up to the full 60,000."


def test_no_effect_is_never_shipped():
    for seed in (21, 23):
        m = analyse(simulate(seed=seed, effect_scale=0.0), PLAN)
        assert m["decision"].startswith("INCONCLUSIVE"), f"seed {seed}: with no effect the interval includes 0, got {m['decision']!r}."
        assert not any(s["significant"] for s in m["segments"]), "no segment survives the correction when there is no effect."


def test_an_srm_invalidates_the_experiment_before_any_metric_is_read():
    m = analyse(simulate(seed=21, drop_web=0.25), PLAN)
    assert m["decision"].startswith("INVALID") and "sample ratio mismatch" in m["decision"], "when the arm sizes break the planned split the decision must begin with INVALID and mention a sample ratio mismatch, before any metric is read."
    assert not m["trust"]["srm_ok"] and m["trust"]["srm_p"] < 1e-10, "the trust section must record the failure: srm_ok False and a tiny srm_p."
    assert m["primary"] is None and m["adjusted"] is None and m["guardrail"] is None and m["segments"] is None, "after an SRM no metric is reported: the lift would be an artefact."


def test_a_guardrail_violation_blocks_a_real_win():
    m = analyse(simulate(seed=21, latency=80.0), PLAN)
    assert m["adjusted"]["ci_low"] > 0, "(setup) the conversion effect is real."
    assert m["decision"].startswith("DO NOT SHIP") and "guardrail" in m["decision"].lower(), f"a latency increase of 80 ms against a 50 ms tolerance blocks the launch, got {m['decision']!r}."
    assert not m["guardrail"]["ok"], "the guardrail section must report ok = False when latency rises beyond the tolerance."
    strict = analyse(simulate(seed=21), {**PLAN, "margin_ms": 20.0})
    assert strict["decision"].startswith("DO NOT SHIP") and strict["guardrail"]["margin"] == 20.0, "the margin comes from the plan (30 ms is above a 20 ms tolerance)."


def test_duplicated_events_are_removed_first():
    clean = analyse(simulate(seed=21), PLAN)
    dup = analyse(simulate(seed=21, dup=0.02), PLAN)
    assert dup["trust"]["duplicates_removed"] == 1200 and dup["decision"] == clean["decision"], "duplicate events must be removed before any counting (1200 here), and removing them must restore the same decision as the clean data."
    assert abs(dup["primary"]["lift"] - clean["primary"]["lift"]) < 1e-12 and dup["trust"]["srm_p"] == clean["trust"]["srm_p"], "duplicates are dropped before every count and every test."
