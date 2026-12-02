import numpy as np
import pandas as pd

from solution import adjusted_effect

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


def test_recovers_the_true_effect_and_the_naive_difference_does_not():
    d = make_observational()
    naive = d.loc[d["T"] == 1, "Y"].mean() - d.loc[d["T"] == 0, "Y"].mean()
    assert naive > 12, f"(sanity) the naive difference {naive:.1f} is far above the true effect 5."
    r = adjusted_effect(d, "T", "Y", ["z_inc", "z_age"])
    assert r["ci_low"] < 5.0 < r["ci_high"], f"the 95% interval [{r['ci_low']:.2f}, {r['ci_high']:.2f}] must contain the true effect 5."
    assert abs(r["effect"] - 5.0) < 0.5 and 0.05 < r["se"] < 0.3, "the effect is about 5 with a standard error of about 0.13."
    assert abs((r["ci_high"] - r["ci_low"]) / 2 - 1.96 * r["se"]) < 1e-3, "a 95% interval: effect -/+ 1.96 se."


def test_omitting_a_confounder_leaves_bias():
    d = make_observational()
    partial = adjusted_effect(d, "T", "Y", ["z_inc"])
    assert partial["effect"] > 6.5, f"leaving out the age score leaves a bias (about +2): {partial['effect']:.2f}."
    none = adjusted_effect(d, "T", "Y", [])
    assert abs(none["effect"] - (d.loc[d["T"] == 1, "Y"].mean() - d.loc[d["T"] == 0, "Y"].mean())) < 1e-9, "with no confounders the coefficient is the naive difference in means."


def test_works_with_other_column_names_and_does_not_modify_the_data():
    d = make_observational(seed=32).rename(columns={"T": "premium", "Y": "spend", "z_inc": "income_score", "z_age": "age_score"})
    before = d.copy()
    r = adjusted_effect(d, "premium", "spend", ["income_score", "age_score"])
    assert abs(r["effect"] - 5.0) < 0.6 and d.equals(before), "take column names from the arguments (no hard-coded T, Y), recover an effect near 5, and do not modify the input data frame."


def test_an_unmeasured_confounder_cannot_be_adjusted_away():
    d = make_observational(seed=33, hidden=True)
    r = adjusted_effect(d, "T", "Y", ["z_inc", "z_age"])
    assert r["effect"] > 8, f"with an unmeasured confounder (enthusiasm) the adjusted effect {r['effect']:.1f} is still far above 5: no method can adjust for what is not in the data."
