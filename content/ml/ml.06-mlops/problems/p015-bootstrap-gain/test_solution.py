import numpy as np
from sklearn.metrics import roc_auc_score

from solution import auc_gain, should_promote


def test_identical_models_give_exactly_zero(scores):
    y, strong, _ = scores
    mean, (lo, hi) = auc_gain(y, strong, strong, n_boot=60)
    assert abs(mean) < 1e-12 and abs(lo) < 1e-12 and abs(hi) < 1e-12, \
        f"Two identical models must give mean 0 and interval (0, 0); got {mean}, ({lo}, {hi}). Use the SAME resampled indices for both models (paired bootstrap)."


def test_return_types_and_order(scores):
    y, strong, weak = scores
    mean, interval = auc_gain(y, weak, strong, n_boot=80)
    lo, hi = interval
    assert isinstance(mean, float) and isinstance(lo, float) and isinstance(hi, float), "Return plain floats: (mean, (lo, hi))."
    assert lo <= mean <= hi, f"The mean {mean:.4f} should lie inside its own interval ({lo:.4f}, {hi:.4f}): lo = 2.5th percentile, hi = 97.5th."


def test_the_interval_surrounds_the_observed_gain(scores):
    y, strong, weak = scores
    observed = roc_auc_score(y, strong) - roc_auc_score(y, weak)
    mean, (lo, hi) = auc_gain(y, weak, strong, n_boot=120)
    assert lo < observed < hi, f"The observed gain {observed:.4f} should fall inside the bootstrap interval ({lo:.4f}, {hi:.4f}). Is the sign (candidate minus champion) right?"
    assert abs(mean - observed) < 0.02, f"The bootstrap mean {mean:.4f} should be close to the observed gain {observed:.4f}."


def test_same_seed_same_answer_other_seed_other_answer(scores):
    y, strong, weak = scores
    a = auc_gain(y, weak, strong, n_boot=50, seed=3)
    b = auc_gain(y, weak, strong, n_boot=50, seed=3)
    c = auc_gain(y, weak, strong, n_boot=50, seed=4)
    assert a == b, "The same seed must give exactly the same result (use np.random.default_rng(seed))."
    assert a != c, "A different seed must resample differently."


def test_resamples_with_one_class_are_skipped():
    y = np.array([0] * 38 + [1] * 2)                    # two positives only: many resamples contain none
    rng = np.random.default_rng(0)
    p1, p2 = rng.random(40), rng.random(40)
    mean, (lo, hi) = auc_gain(y, p1, p2, n_boot=120)
    assert np.isfinite([mean, lo, hi]).all(), "Skip a resample whose labels are all one class: roc_auc_score would raise ValueError there."


def test_should_promote_clear_cases(scores):
    y, strong, weak = scores
    better = should_promote(y, weak, strong, n_boot=100)
    assert better["promote"] is True and better["interval"][0] > 0.1, f"A strong model against random noise must pass the gate; got {better}."
    worse = should_promote(y, strong, weak, n_boot=100)
    assert worse["promote"] is False and worse["interval"][1] < 0, f"A random model must not replace a strong one; got {worse}."


def test_identical_models_are_not_promoted(scores):
    y, strong, _ = scores
    r = should_promote(y, strong, strong, n_boot=50)
    assert r["promote"] is False, "No gain at all: lower bound 0 is not greater than min_gain 0 (the rule is strictly greater)."
    assert should_promote(y, strong, strong, n_boot=50, min_gain=-0.01)["promote"] is True, "With min_gain = -0.01 a lower bound of 0 is above the limit."


def test_min_gain_is_a_real_threshold(scores):
    y, strong, weak = scores
    assert should_promote(y, weak, strong, n_boot=100, min_gain=0.5)["promote"] is False, "The lower bound is far below 0.5; promote must be False."


def test_result_keys(scores):
    y, strong, weak = scores
    r = should_promote(y, weak, strong, n_boot=50)
    assert set(r) == {"gain", "interval", "promote"} and len(r["interval"]) == 2, "Return the keys gain, interval (a pair) and promote."
