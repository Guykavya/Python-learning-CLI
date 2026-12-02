import numpy as np
import pytest
from scipy import stats

from solution import welch


def test_equals_scipy_with_unequal_variances_and_sizes():
    rng = np.random.default_rng(1)
    yc, yt = rng.normal(50, 20, 3000), rng.normal(51.5, 25, 3200)
    ours, ref = welch(yc, yt), stats.ttest_ind(yt, yc, equal_var=False)
    ci = ref.confidence_interval(0.95)
    assert abs(ours["t"] - ref.statistic) < 1e-9 and abs(ours["p_value"] - ref.pvalue) < 1e-9, "t = diff / sqrt(var_c/n_c + var_t/n_t) with ddof = 1."
    assert abs(ours["df"] - ref.df) < 1e-6, "the Welch-Satterthwaite degrees of freedom."
    assert abs(ours["ci_low"] - ci.low) < 1e-9 and abs(ours["ci_high"] - ci.high) < 1e-9, "interval = diff -/+ t quantile (with df) * se."
    assert abs(ours["diff"] - (yt.mean() - yc.mean())) < 1e-12 and abs(ours["se"] - (ours["diff"] / ours["t"])) < 1e-9, "diff = mean treatment - mean control, and se = sqrt(var_c / n_c + var_t / n_t) with ddof = 1."


def test_small_samples_alpha_and_lists():
    a, b = [3.0, 5.0, 4.0, 6.0], [7.0, 9.0, 8.0, 12.0, 10.0]
    r = welch(a, b, alpha=0.1)
    ref = stats.ttest_ind(b, a, equal_var=False).confidence_interval(0.90)
    assert abs(r["ci_low"] - ref.low) < 1e-9 and abs(r["ci_high"] - ref.high) < 1e-9, "alpha = 0.1 gives a 90% interval (the chapter uses it for one-sided guardrails)."


def test_direction_and_errors():
    assert welch([1.0, 2.0, 3.0], [11.0, 12.0, 13.0])["diff"] == 10.0, "diff = treatment (second argument) minus control (first)."
    with pytest.raises(ValueError):
        welch([1.0], [1.0, 2.0])
