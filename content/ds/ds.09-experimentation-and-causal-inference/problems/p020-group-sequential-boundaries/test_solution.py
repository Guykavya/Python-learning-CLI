import numpy as np

from solution import obf_boundaries


def test_the_shape_is_c_times_sqrt_K_over_k():
    b = obf_boundaries(5)
    assert b.shape == (5,) and np.all(np.diff(b) < 0), "the boundaries fall from look 1 to look K."
    k = np.arange(1, 6)
    assert np.allclose(b * np.sqrt(k), b[0] * np.ones(5), rtol=1e-9), "b_k = c sqrt(K/k), so b_k * sqrt(k) is the same at every look."
    assert abs(b[0] / b[-1] - np.sqrt(5)) < 1e-9, "the first boundary divided by the last must be sqrt(K) for K = 5 looks, because b_k = c * sqrt(K / k)."


def test_close_to_the_published_values_for_five_looks():
    b = obf_boundaries(5)
    assert 4.2 < b[0] < 4.9, f"first boundary {b[0]:.2f}: published 4.56."
    assert 1.90 < b[-1] < 2.20, f"last boundary {b[-1]:.2f}: published 2.04, close to the usual 1.96."
    assert b[0] > 1.8 * b[-1], "the first look is much stricter than the last."


def test_the_overall_false_positive_rate_is_five_percent():
    for K, seed in [(3, 0), (5, 1), (10, 2)]:
        b = obf_boundaries(K, seed=seed)
        r = np.random.default_rng(100 + seed)
        Z = r.normal(size=(40_000, K)).cumsum(axis=1) / np.sqrt(np.arange(1, K + 1))
        rate = float((np.abs(Z) > b).any(axis=1).mean())
        assert abs(rate - 0.05) < 0.012, f"K={K}: applied to fresh null simulations the boundaries reject {rate:.3f} of the time; it should be about 0.05."


def test_alpha_and_single_look_and_reproducibility():
    assert obf_boundaries(5, alpha=0.01)[-1] > obf_boundaries(5, alpha=0.05)[-1], "a stricter alpha gives higher boundaries."
    assert 1.85 < obf_boundaries(1)[0] < 2.10, "one look is the ordinary two-sided test: 1.96."
    assert np.array_equal(obf_boundaries(4, seed=3), obf_boundaries(4, seed=3)), "the same seed must give identical boundaries: create the random generator from the seed inside the function."
