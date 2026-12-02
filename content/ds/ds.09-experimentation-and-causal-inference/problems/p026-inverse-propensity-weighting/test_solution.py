import numpy as np
import pandas as pd

from solution import ipw_effect, wsmd

def make_observational(n=20_000, seed=31, hidden=False):
    """Customers choose a premium plan; richer and older customers choose it more and also spend more. TRUE effect = +5."""
    r = np.random.default_rng(seed)
    age = r.normal(40, 10, n)
    income = r.lognormal(10.5, 0.4, n)
    z_inc, z_age = (np.log(income) - 10.5) / 0.4, (age - 40) / 10
    enthusiasm = r.normal(0, 1, n)
    logit = -0.4 + 1.2 * z_inc + 0.6 * z_age + (1.0 * enthusiasm if hidden else 0.0)
    T = (r.random(n) < 1 / (1 + np.exp(-logit))).astype(int)
    Y = 50 + 9 * z_inc + 4 * z_age + (6 * enthusiasm if hidden else 0.0) + 5.0 * T + r.normal(0, 8, n)
    return pd.DataFrame({"T": T, "Y": Y, "z_inc": z_inc, "z_age": z_age})


def test_wsmd_by_hand():
    x = np.array([1.0, 3.0, 2.0, 6.0])
    t = np.array([1, 1, 0, 0])
    assert abs(wsmd(x, t, np.ones(4)) - (2.0 - 4.0) / 1.0) < 1e-12 or abs(wsmd(x, t, np.ones(4)) - (2.0 - 4.0) / np.sqrt((2.0 + 8.0) / 2)) < 1e-12, "(2 - 4) / sqrt((var_t + var_c) / 2) with the variances of each group (ddof = 1)."
    w = np.array([1.0, 3.0, 1.0, 1.0])
    assert abs(wsmd(x, t, w) - ((1 * 1 + 3 * 3) / 4 - 4.0) / np.sqrt(5.0)) < 1e-12, "the weights change the means, not the variances."


def test_recovers_the_effect_and_balances_the_covariates():
    for seed in (31, 32):
        d = make_observational(seed=seed)
        r = ipw_effect(d, "T", "Y", ["z_inc", "z_age"])
        assert abs(r["effect"] - 5.0) / 5.0 < 0.15, f"seed {seed}: IPW estimate {r['effect']:.2f}, within 15% of the true effect 5 expected."
        assert all(abs(v) > 0.4 for v in r["smd_before"].values()), "before weighting treated and untreated differ a lot (SMD above 0.4)."
        assert all(abs(v) < 0.1 for v in r["smd_after"].values()), f"after weighting every SMD must be below 0.1: {r['smd_after']}"
        assert 3000 < r["ess"] < 0.8 * len(d) and r["max_weight"] > 10, f"extreme weights cost information: effective sample size {r['ess']:.0f} of {len(d)}."


def test_a_missing_confounder_is_not_balanced_and_leaves_bias():
    d = make_observational()
    r = ipw_effect(d, "T", "Y", ["z_inc"])
    assert r["effect"] > 6.5, "weighting on income alone leaves the age confounding: the estimate is about 7.6."


def test_clip_changes_the_weights():
    d = make_observational()
    strict = ipw_effect(d, "T", "Y", ["z_inc", "z_age"], clip=0.1)
    loose = ipw_effect(d, "T", "Y", ["z_inc", "z_age"], clip=0.001)
    assert strict["max_weight"] <= 10.0 + 1e-9 and loose["max_weight"] > strict["max_weight"], "clip = 0.1 bounds every weight by 1 / 0.1 = 10."
    assert strict["ess"] > loose["ess"], "clipping trades bias for variance: a larger effective sample size."
