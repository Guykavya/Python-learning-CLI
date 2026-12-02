import pytest
from scipy import stats

from solution import posterior


def test_flat_prior_with_no_conversions():
    r = posterior(0, 100)
    assert (r["a"], r["b"]) == (1, 101) and abs(r["mean"] - 1 / 102) < 1e-12, "Beta(a + x, b + n - x) = Beta(1, 101)."
    assert r["ci_low"] < 0.001 and abs(r["ci_high"] - stats.beta.ppf(0.975, 1, 101)) < 1e-12 and 0.03 < r["ci_high"] < 0.04, "with zero conversions the upper credible bound is still clearly above zero (about 3.6%)."


def test_informative_prior_and_data():
    r = posterior(100, 1000, a=10, b=90)
    assert (r["a"], r["b"]) == (110, 990) and abs(r["mean"] - 0.1) < 1e-12, "the posterior is Beta(a + conversions, b + non-conversions) and its mean is a / (a + b): did you ignore the prior or mix up the two parameters?"
    lo, hi = stats.beta.ppf([0.025, 0.975], 110, 990)
    assert abs(r["ci_low"] - lo) < 1e-12 and abs(r["ci_high"] - hi) < 1e-12, "the 95% credible interval is the 2.5% and 97.5% quantiles of the Beta posterior (stats.beta.ppf)."


def test_data_beat_the_prior_as_n_grows_and_the_interval_shrinks():
    small, big = posterior(12, 60), posterior(12_000, 60_000)
    assert abs(big["mean"] - 0.2) < 1e-3 and (big["ci_high"] - big["ci_low"]) < 0.2 * (small["ci_high"] - small["ci_low"]), "a thousand times the data: a much narrower interval around the observed rate."


def test_prior_pulls_small_samples_towards_itself():
    flat, informed = posterior(12, 60), posterior(12, 60, a=10, b=90)
    assert informed["mean"] < flat["mean"], "an informative prior of about 10% pulls the 20% observed rate down."


def test_bad_input():
    for args in [(5, 3), (-1, 10), (1, -2)]:
        with pytest.raises(ValueError):
            posterior(*args)
    with pytest.raises(ValueError):
        posterior(1, 10, a=0)
