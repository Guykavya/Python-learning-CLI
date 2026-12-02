import math
import time

from scipy import stats

from solution import simulate_power

def n_per_arm_prop(p1, delta, alpha=0.05, power=0.8):
    p2 = p1 + delta
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return (za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / delta ** 2


def test_power_at_the_planned_sample_size():
    n = math.ceil(n_per_arm_prop(0.10, 0.005))
    assert n == 57760, f"the planned sample size is {n}: use the ceiling of the formula for 10% to 10.5%."
    power = simulate_power(0.10, 0.005, n)
    assert 0.77 < power < 0.83, f"simulated power {power:.3f}: at the planned n it should be about 0.80 (0.796 in the chapter)."
    n2 = math.ceil(n_per_arm_prop(0.30, 0.02))
    assert 0.77 < simulate_power(0.30, 0.02, n2, seed=3) < 0.83, "the formula also holds on another base rate."


def test_power_falls_with_less_data_or_a_smaller_lift():
    n = 57760
    assert 0.47 < simulate_power(0.10, 0.005, n // 2) < 0.54, "half the sample: power about 0.50."
    assert simulate_power(0.10, 0.0025, n) < 0.35, "if the real lift is half the planned one, power collapses to about 0.29."


def test_no_effect_gives_the_false_positive_rate():
    rate = simulate_power(0.10, 0.0, 57760)
    assert 0.04 < rate < 0.06, f"false-positive rate {rate:.3f}: with no effect the test rejects alpha = 5% of the time."
    assert simulate_power(0.10, 0.0, 5000, alpha=0.01, seed=2) < 0.02, "alpha = 0.01 gives a 1% false-positive rate."


def test_seed_and_speed():
    t0 = time.perf_counter()
    a = simulate_power(0.10, 0.005, 57760, seed=5)
    assert time.perf_counter() - t0 < 5.0, "draw all simulations at once with r.binomial(n, p, sims): a Python loop is far too slow."
    assert a == simulate_power(0.10, 0.005, 57760, seed=5) and a != simulate_power(0.10, 0.005, 57760, seed=6), "the same seed gives the same answer."
