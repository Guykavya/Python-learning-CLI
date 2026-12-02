import math

import pytest
from statsmodels.stats.proportion import confint_proportions_2indep, proportions_ztest

from solution import two_prop_test


def test_equals_statsmodels():
    r = two_prop_test(1000, 10_000, 1060, 10_000)
    z, p = proportions_ztest([1060, 1000], [10_000, 10_000])
    lo, hi = confint_proportions_2indep(1060, 10_000, 1000, 10_000, method="wald")
    assert abs(r["z"] - z) < 1e-9 and abs(r["p_value"] - p) < 1e-9, "z uses the POOLED rate; the p-value is two-sided."
    assert abs(r["ci_low"] - lo) < 1e-9 and abs(r["ci_high"] - hi) < 1e-9, "the interval uses the UNPOOLED standard error."
    assert abs(r["diff"] - 0.006) < 1e-12 and abs(r["relative_lift"] - 0.06) < 1e-9 and r["p_control"] == 0.1 and abs(r["p_treatment"] - 0.106) < 1e-12, "diff = p_treatment - p_control, relative_lift = diff / p_control, and the two rates are conversions / users per arm."


def test_unequal_arms_and_alpha():
    a = two_prop_test(130, 1000, 190, 1500)
    z, p = proportions_ztest([190, 130], [1500, 1000])
    lo, hi = confint_proportions_2indep(190, 1500, 130, 1000, method="wald", alpha=0.01)
    assert abs(a["z"] - z) < 1e-9 and abs(a["p_value"] - p) < 1e-9, "with unequal arms the pooled rate uses total conversions over total users, and z has the treatment-minus-control sign."
    b = two_prop_test(130, 1000, 190, 1500, alpha=0.01)
    assert abs(b["ci_low"] - lo) < 1e-9 and abs(b["ci_high"] - hi) < 1e-9, "alpha is a parameter: a 99% interval is wider."
    assert b["ci_high"] - b["ci_low"] > a["ci_high"] - a["ci_low"], "the 99% interval must be wider than the 95% one: did you ignore alpha when picking the normal quantile?"


def test_the_interval_and_the_p_value_agree_roughly():
    r = two_prop_test(1000, 10_000, 1040, 10_000)
    assert r["p_value"] > 0.3 and r["ci_low"] < 0 < r["ci_high"], "a difference of 0.4 points with 10,000 users per arm is inconclusive."


def test_no_variation_and_bad_input():
    r = two_prop_test(0, 100, 0, 100)
    assert r["z"] == 0.0 and r["p_value"] == 1.0, "no conversions at all: z = 0, p = 1 (no division by zero)."
    for bad in [(-1, 10, 1, 10), (11, 10, 1, 10), (1, 0, 1, 10), (1, 10, 1, -5)]:
        with pytest.raises(ValueError):
            two_prop_test(*bad)
