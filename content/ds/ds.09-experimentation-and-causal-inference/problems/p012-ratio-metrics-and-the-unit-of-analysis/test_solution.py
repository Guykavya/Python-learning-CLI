import numpy as np

from solution import ratio_metric_se


def users(n=4000, seed=4):
    r = np.random.default_rng(seed)
    views = r.poisson(r.gamma(1.5, 20, n)) + 1                      # very different activity per user
    clicks = r.binomial(views, r.beta(2, 38, n))                    # every user has their own click propensity
    return clicks, views


def test_hand_computed_example():
    R, se = ratio_metric_se([1, 0, 3], [10, 10, 20])
    assert abs(R - 0.1) < 1e-12, "R = total clicks / total views."
    assert abs(se - np.sqrt(1 / 3) / (40 / 3)) < 1e-9, "se = sqrt((Var C - 2 R Cov(C, V) + R^2 Var V) / n) / mean(V), all with ddof = 1."


def test_agrees_with_a_bootstrap_over_users_and_not_with_the_naive_error():
    clicks, views = users()
    R, se = ratio_metric_se(clicks, views)
    n = len(clicks)
    idx = np.random.default_rng(0).integers(0, n, (2000, n))
    boot = (clicks[idx].sum(1) / views[idx].sum(1)).std()
    assert abs(se / boot - 1) < 0.15, f"delta-method se {se:.5f} against a bootstrap over users {boot:.5f}."
    naive = np.sqrt(R * (1 - R) / views.sum())
    assert se > 1.3 * naive, f"the impression-level error {naive:.5f} is far too small when users differ in activity; the honest one is {se:.5f}."


def test_equal_views_reduce_to_a_plain_mean():
    c = np.array([2, 4, 6, 8, 10.0])
    R, se = ratio_metric_se(c, np.full(5, 10.0))
    assert abs(R - 0.6) < 1e-12 and abs(se - np.std(c / 10, ddof=1) / np.sqrt(5)) < 1e-9, "with equal views the ratio is a plain mean of the per-user rates."
