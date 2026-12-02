import pytest
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import proportion_effectsize

from solution import n_per_arm_mean, n_per_arm_prop


def test_the_chapter_numbers():
    assert abs(n_per_arm_prop(0.10, 0.01) - 14748.045) < 0.01, "n = (z_a + z_b)^2 [p1(1-p1) + p2(1-p2)] / delta^2 with z from norm.ppf(1 - alpha/2) and norm.ppf(power)."
    assert abs(n_per_arm_prop(0.10, 0.005) - 57759.906) < 0.01, "a smaller difference needs far more users (n grows like 1 / delta^2): check delta is the difference p2 - p1 and not a relative lift."


def test_within_one_percent_of_statsmodels():
    for p1, d, alpha, power in [(0.10, 0.01, 0.05, 0.8), (0.40, 0.01, 0.05, 0.8), (0.05, 0.005, 0.01, 0.9), (0.30, 0.03, 0.05, 0.9)]:
        ref = NormalIndPower().solve_power(effect_size=proportion_effectsize(p1 + d, p1), alpha=alpha, power=power, ratio=1.0)
        ours = n_per_arm_prop(p1, d, alpha, power)
        assert abs(ours - ref) / ref < 0.01, f"p1={p1}, delta={d}: {ours:.0f} against statsmodels {ref:.0f}."


def test_means_equal_statsmodels():
    for sigma, d in [(25.0, 2.0), (10.0, 1.0), (3.0, 0.5)]:
        ref = NormalIndPower().solve_power(effect_size=d / sigma, alpha=0.05, power=0.8, ratio=1.0)
        assert abs(n_per_arm_mean(sigma, d) - ref) / ref < 1e-4, "n = 2 (z_a + z_b)^2 sigma^2 / delta^2."


def test_halving_the_effect_quadruples_the_sample():
    assert abs(n_per_arm_mean(20.0, 1.0) / n_per_arm_mean(20.0, 2.0) - 4.0) < 1e-9, "n goes with 1 / delta^2."
    ratio = n_per_arm_prop(0.10, 0.005) / n_per_arm_prop(0.10, 0.01)
    assert 3.8 < ratio < 4.0, f"for proportions the ratio is about 3.92, got {ratio:.2f}."
    assert n_per_arm_prop(0.10, 0.01, power=0.9) > n_per_arm_prop(0.10, 0.01) and n_per_arm_prop(0.10, 0.01, alpha=0.01) > n_per_arm_prop(0.10, 0.01), "more power or a stricter alpha needs more users."


def test_bad_input():
    for call in (lambda: n_per_arm_prop(0.1, 0.0), lambda: n_per_arm_prop(0.0, 0.01), lambda: n_per_arm_prop(0.99, 0.02), lambda: n_per_arm_mean(0.0, 1.0), lambda: n_per_arm_mean(5.0, 0.0)):
        with pytest.raises(ValueError):
            call()
