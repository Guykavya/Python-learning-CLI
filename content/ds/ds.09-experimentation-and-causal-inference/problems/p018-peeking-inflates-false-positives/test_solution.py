import time

from solution import peeking_false_positive_rate as rate


def test_one_look_is_the_promised_five_percent():
    r = rate(1)
    assert 0.035 < r < 0.065, f"with one look the false-positive rate must be about 5%, got {r:.3f}."


def test_five_looks_inflate_it_clearly():
    r = rate(5)
    assert 0.11 < r < 0.18, f"stopping at the first |z| > 1.96 over 5 looks gives about 14%, got {r:.3f}: the z-statistic at look k is the RUNNING sum divided by sqrt(per_look * k)."


def test_more_looks_more_damage():
    rates = [rate(K, sims=4000, seed=1) for K in (1, 2, 5, 10, 20)]
    assert all(a < b for a, b in zip(rates, rates[1:])), f"the rate must grow with the number of looks: {[round(x, 3) for x in rates]}"
    assert rates[-1] > 0.2, "20 looks: about 25%."


def test_a_stricter_criterion_and_reproducibility():
    assert rate(5, crit=2.4) < rate(5, crit=1.96), "a higher critical value rejects less."
    assert 0.03 < rate(5, crit=2.413, sims=8000, seed=2) < 0.07, "a constant critical value of 2.413 (Pocock) holds 5 looks at about 5%."
    assert rate(5, seed=7) == rate(5, seed=7) and rate(5, seed=7) != rate(5, seed=8), "rate must be reproducible: the same seed gives the same rate and a different seed a different one."


def test_it_is_vectorised():
    t0 = time.perf_counter()
    rate(10, sims=4000)
    assert time.perf_counter() - t0 < 2.0, "draw all simulations at once; a Python loop over simulations is too slow."
