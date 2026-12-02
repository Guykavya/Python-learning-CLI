import numpy as np
import pytest
from statsmodels.stats.multitest import multipletests

from solution import benjamini_hochberg, holm


def test_small_examples():
    assert holm([0.04, 0.001, 0.03, 0.2]).tolist() == [False, True, False, False], "Holm: 0.001 <= 0.05/4 passes, 0.03 > 0.05/3 stops the procedure."
    assert benjamini_hochberg([0.04, 0.001, 0.03, 0.2]).tolist() == [False, True, False, False], "BH: sort the p-values, find the largest k with p_(k) <= k/m * alpha, and reject all up to k."
    p = [0.2, 0.01, 0.03, 0.02]
    assert holm(p).tolist() == [False, True, False, False], "Holm: 0.01 <= 0.0125 yes, 0.02 <= 0.0167 no: stop."
    assert benjamini_hochberg(p).tolist() == [False, True, True, True], "BH: thresholds 0.0125, 0.025, 0.0375, 0.05: 0.01, 0.02 and 0.03 all pass, so the three smallest are rejected."


def test_equal_to_statsmodels_on_random_p_values():
    for seed in range(8):
        r = np.random.default_rng(seed)
        p = np.r_[r.uniform(0, 0.001, 4), r.uniform(0.001, 0.04, 6), r.uniform(0, 1, 40)]
        r.shuffle(p)
        assert (holm(p) == multipletests(p, alpha=0.05, method="holm")[0]).all(), f"Holm differs from statsmodels (seed {seed}); results must be in the ORIGINAL order."
        assert (benjamini_hochberg(p) == multipletests(p, alpha=0.05, method="fdr_bh")[0]).all(), f"BH differs from statsmodels (seed {seed})."
        assert (holm(p, 0.1) == multipletests(p, alpha=0.1, method="holm")[0]).all() and (benjamini_hochberg(p, 0.2) == multipletests(p, alpha=0.2, method="fdr_bh")[0]).all(), f"a different alpha must be honoured by both procedures (seed {seed})."


def test_bh_is_not_a_step_down_rule():
    p = [0.001, 0.049, 0.0499, 0.03, 0.9]
    ref = multipletests(p, alpha=0.05, method="fdr_bh")[0]
    assert benjamini_hochberg(p).tolist() == ref.tolist(), "BH takes the largest k that passes, so a failing p-value in the middle does not stop it."


def test_edge_cases():
    assert holm([0.01]).tolist() == [True] and holm([0.2]).tolist() == [False] and benjamini_hochberg([0.2]).tolist() == [False], "single p-values compare with alpha, and BH with p-values of 0 must reject all of them."
    assert not holm([0.5, 0.6, 0.7]).any() and benjamini_hochberg([0.0, 0.0, 0.0]).all(), "with nothing small, Holm rejects nothing (so no result is True)."
    out = holm(np.array([0.3, 0.001]))
    assert out.dtype == bool and out.shape == (2,), "the result must be a boolean array with one entry per p-value, in the input order, even when given a numpy array."
