import math

import numpy as np
import pytest
from scipy import stats

from solution import paired_fold_diff


def test_example():
    got = paired_fold_diff([0.78, 0.74, 0.80], [0.74, 0.73, 0.78])
    assert got["mean"] == pytest.approx(0.07 / 3), "mean of the differences a - b."
    assert got["std"] == pytest.approx(0.0152753, abs=1e-6), "sample standard deviation: divide by n - 1."
    assert got["t"] == pytest.approx(2.6458, abs=1e-3), "t = mean / (std / sqrt(n))."


@pytest.mark.parametrize("seed", [0, 1, 2, 3])
def test_matches_scipy_paired_t(seed):
    rng = np.random.default_rng(seed)
    a = rng.normal(0.75, 0.03, 8)
    b = a - rng.normal(0.01, 0.01, 8)
    got = paired_fold_diff(a.tolist(), b.tolist())
    assert got["t"] == pytest.approx(stats.ttest_rel(a, b).statistic, rel=1e-9), "must equal scipy.stats.ttest_rel(a, b).statistic."
    assert got["std"] == pytest.approx(np.std(a - b, ddof=1), rel=1e-9), "std is the sample standard deviation (ddof=1) of the per-fold differences a - b."


def test_sign_and_swap():
    a, b = [0.8, 0.7, 0.9, 0.75], [0.7, 0.72, 0.8, 0.7]
    x, y = paired_fold_diff(a, b), paired_fold_diff(b, a)
    assert x["t"] == pytest.approx(-y["t"]) and x["mean"] == pytest.approx(-y["mean"]), "swapping the models flips the sign and nothing else."


def test_zero_variance_rules():
    assert paired_fold_diff([1, 2, 3], [1, 2, 3])["t"] == 0.0, "identical scores: t = 0.0."
    assert paired_fold_diff([2, 3, 4], [1, 2, 3])["t"] == math.inf, "constant positive difference: t = inf."
    assert paired_fold_diff([1, 2, 3], [2, 3, 4])["t"] == -math.inf, "constant negative difference: t = -inf."
