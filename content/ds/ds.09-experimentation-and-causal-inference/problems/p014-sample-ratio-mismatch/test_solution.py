import pytest
from scipy import stats

from solution import srm_check


def test_the_chapter_examples():
    for nc, nt, chi2, p in [(50_215, 49_785, 1.85, 0.174), (50_500, 49_500, 10.0, 0.00157), (51_000, 49_000, 40.0, 2.54e-10)]:
        c, pv = srm_check(nc, nt)
        assert abs(c - chi2) < 0.01 and abs(pv / p - 1) < 0.02, f"{nc} vs {nt}: chi-square {chi2}, p-value {p}."


def test_equals_scipy_chisquare_for_other_shares():
    c, p = srm_check(2_100, 7_900, planned_treatment_share=0.8)
    ref = stats.chisquare([2_100, 7_900], [2_000, 8_000])
    assert abs(c - ref.statistic) < 1e-9 and abs(p - ref.pvalue) < 1e-12, "expected counts: total * (1 - share) and total * share."
    assert srm_check(10_000, 10_000)[1] == pytest.approx(1.0), "a perfect split has p = 1."


def test_a_small_looking_shortfall_is_a_big_surprise():
    assert srm_check(50_000, 51_000)[1] < 0.01, "a 1,000-user gap at 100,000 users is far beyond what a fair coin produces."
    assert srm_check(50_100, 49_900)[1] > 0.05, "a 200-user gap is normal noise."


def test_bad_input():
    for args in [(-1, 10), (0, 0)]:
        with pytest.raises(ValueError):
            srm_check(*args)
    with pytest.raises(ValueError):
        srm_check(10, 10, planned_treatment_share=1.0)
