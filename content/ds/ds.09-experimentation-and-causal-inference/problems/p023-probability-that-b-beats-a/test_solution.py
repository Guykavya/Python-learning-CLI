import numpy as np

from solution import bayes_ab


def test_symmetric_data_give_one_half():
    r = bayes_ab(500, 5000, 500, 5000)
    assert abs(r["p_better"] - 0.5) < 0.008, f"identical data in both arms: P(better) = 0.5 up to the Monte-Carlo error (SE 0.0016), got {r['p_better']:.4f}."
    assert abs(r["mean_lift"]) < 5e-4 and r["ci"][0] < 0 < r["ci"][1], f"with identical data the mean lift should be near 0 and the interval must contain 0, got mean {r['mean_lift']!r}."


def test_the_chapter_example():
    r = bayes_ab(1000, 10_000, 1060, 10_000)
    big = np.random.default_rng(99)
    d = big.beta(1061, 8941, 2_000_000) - big.beta(1001, 9001, 2_000_000)
    assert abs(r["p_better"] - (d > 0).mean()) < 0.006, f"P(treatment better) = {r['p_better']:.4f}; the chapter reports 0.919."
    assert abs(r["mean_lift"] - 0.006) < 3e-4 and abs(r["ci"][0] + 0.0024) < 6e-4 and abs(r["ci"][1] - 0.0144) < 6e-4, "mean lift +0.006, interval [-0.0024, +0.0144]."
    assert r["loss_ship"] < r["loss_hold"] and abs(r["loss_ship"] - 0.00016) < 6e-5 and abs(r["loss_hold"] - 0.00617) < 3e-4, "expected loss: loss_ship is the average of max(a_rate - b_rate, 0), loss_hold the average of max(b_rate - a_rate, 0), over the posterior draws."


def test_the_expected_losses_add_up_to_the_mean_lift():
    r = bayes_ab(300, 4000, 345, 4100, a=2, b=18, draws=50_000, seed=3)
    assert abs((r["loss_hold"] - r["loss_ship"]) - r["mean_lift"]) < 1e-12, "E[max(d, 0)] - E[max(-d, 0)] = E[d]."


def test_prior_and_seed():
    flat = bayes_ab(7, 60, 12, 60)
    informed = bayes_ab(7, 60, 12, 60, a=10, b=90)
    assert informed["p_better"] < flat["p_better"] and informed["mean_lift"] < flat["mean_lift"], "an informative prior of 10% shrinks the lift of a tiny test (chapter: 0.89 -> 0.81)."
    assert bayes_ab(7, 60, 12, 60, seed=4) == bayes_ab(7, 60, 12, 60, seed=4) and bayes_ab(7, 60, 12, 60, seed=4) != bayes_ab(7, 60, 12, 60, seed=5), "the same seed must give the same result and a different seed a different one: pass the seed to default_rng."
