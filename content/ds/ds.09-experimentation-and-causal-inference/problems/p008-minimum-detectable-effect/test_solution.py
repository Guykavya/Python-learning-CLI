import pytest
from scipy import stats

from solution import mde_prop

def n_per_arm_prop(p1, delta, alpha=0.05, power=0.8):
    p2 = p1 + delta
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / delta ** 2


def test_it_inverts_the_sample_size_formula():
    for p1 in (0.05, 0.10, 0.40):
        for n in (2_000, 20_000, 500_000):
            d = mde_prop(p1, n)
            assert d > 0, f"the minimum detectable effect must be positive, got {d!r} for p1={p1}, n={n}."
            assert abs(n_per_arm_prop(p1, d) - n) / n < 0.002, f"p1={p1}, n={n}: n_per_arm_prop(p1, mde) must give back n (got {n_per_arm_prop(p1, d):.0f})."


def test_the_chapter_table():
    for n, expected in [(140_000, 0.0032), (280_000, 0.0023), (560_000, 0.0016), (1_120_000, 0.0011)]:
        assert abs(mde_prop(0.10, n) - expected) < 6e-5, f"n = {n}: about {expected} (a 10% base)."


def test_more_users_detect_smaller_effects_and_more_power_costs_effect():
    assert mde_prop(0.10, 40_000) < mde_prop(0.10, 10_000), "more users: a smaller detectable effect."
    ratio = mde_prop(0.10, 10_000) / mde_prop(0.10, 40_000)
    assert 1.9 < ratio < 2.1, "four times the users halves the MDE (it goes with 1 / sqrt(n))."
    assert mde_prop(0.10, 20_000, power=0.9) > mde_prop(0.10, 20_000, power=0.8), "asking for more power makes the MDE larger."


def test_bad_input():
    with pytest.raises(ValueError):
        mde_prop(0.1, 0)
