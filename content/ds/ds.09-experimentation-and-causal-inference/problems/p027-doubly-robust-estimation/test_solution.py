import numpy as np
import pandas as pd
import pytest
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression

from solution import aipw_effect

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

BOTH, NO_AGE = ["z_inc", "z_age"], ["z_inc"]


def regression_only(d, cols):
    return sm.OLS(d["Y"], sm.add_constant(d[["T"] + cols])).fit().params["T"]


def ipw_only(d, cols):
    t, y = d["T"].to_numpy(), d["Y"].to_numpy()
    e = np.clip(LogisticRegression(C=1e6, max_iter=2000).fit(d[cols], t).predict_proba(d[cols])[:, 1], 0.01, 0.99)
    w = np.where(t == 1, 1 / e, 1 / (1 - e))
    return np.average(y[t == 1], weights=w[t == 1]) - np.average(y[t == 0], weights=w[t == 0])


@pytest.mark.parametrize("seed", [31, 32])
def test_both_models_right(seed):
    d = make_observational(seed=seed)
    est = aipw_effect(d, "T", "Y", BOTH, BOTH)
    assert abs(est - 5.0) < 0.6, f"AIPW with both models right: {est:.2f}, expected about 5."
    assert isinstance(est, float), "return a plain Python float, for example float(...) of the mean."


@pytest.mark.parametrize("seed", [31, 32])
def test_still_right_when_the_outcome_model_is_wrong(seed):
    d = make_observational(seed=seed)
    est = aipw_effect(d, "T", "Y", NO_AGE, BOTH)
    assert abs(est - 5.0) < 0.6, f"the outcome model misses the age confounder, but the propensity model is right: AIPW should still give about 5, got {est:.2f}."
    assert regression_only(d, NO_AGE) > 6.5, "(sanity) the regression with the same misspecified outcome model is biased by about 2."


@pytest.mark.parametrize("seed", [31, 32])
def test_still_right_when_the_propensity_model_is_wrong(seed):
    d = make_observational(seed=seed)
    est = aipw_effect(d, "T", "Y", BOTH, NO_AGE)
    assert abs(est - 5.0) < 0.6, f"the propensity model misses the age confounder, but the outcome model is right: AIPW should still give about 5, got {est:.2f}."
    assert ipw_only(d, NO_AGE) > 6.5, "(sanity) IPW with the same misspecified propensity model is biased by about 2."


def test_it_does_not_modify_the_data_and_uses_the_given_columns():
    d = make_observational(seed=34)
    before = d.copy()
    aipw_effect(d, "T", "Y", BOTH, BOTH)
    assert d.equals(before), "do not modify the data frame given to you: work on copies of the columns."
    d2 = d.rename(columns={"T": "plan", "Y": "spend"})
    assert abs(aipw_effect(d2, "plan", "spend", BOTH, BOTH) - aipw_effect(d, "T", "Y", BOTH, BOTH)) < 1e-9, "use the column names passed in, not hard-coded ones: the same data under new names must give the same estimate."
