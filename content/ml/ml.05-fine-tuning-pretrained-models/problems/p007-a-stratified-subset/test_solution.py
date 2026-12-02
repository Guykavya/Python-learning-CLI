import numpy as np
import pytest

from solution import stratified_subset


def test_shares_kept_on_sorted_labels():
    y = np.array([0] * 80 + [1] * 20)
    idx = np.asarray(stratified_subset(y, 50, seed=3))
    assert len(idx) == 50, f"{len(idx)} indices: 0.8 * 50 = 40 and 0.2 * 50 = 10."
    assert int(y[idx].sum()) == 10, "class 1 is 20% of y, so 10 of the 50; the labels are sorted, so do not take the first n."


def test_three_classes_within_one_example():
    y = np.array([2] * 5 + [0] * 7 + [1] * 3)
    idx = np.asarray(stratified_subset(y, 6, seed=0))
    counts = np.bincount(y[idx], minlength=3)
    want = 6 * np.bincount(y) / len(y)
    assert np.all(np.abs(counts - want) <= 1), f"class counts {counts.tolist()} should be within 1 of {want.round(2).tolist()}."


def test_sorted_distinct_valid():
    y = np.random.default_rng(0).integers(0, 3, 200)
    idx = np.asarray(stratified_subset(y, 60, seed=1))
    assert list(idx) == sorted(idx), "return the indices sorted."
    assert len(set(idx.tolist())) == len(idx), "indices must be distinct: rng.choice(..., replace=False)."
    assert idx.min() >= 0 and idx.max() < len(y), "indices must point into y."


def test_reproducible_and_seed_dependent():
    y = np.array([0, 1] * 50)
    a, b, c = stratified_subset(y, 20, seed=5), stratified_subset(y, 20, seed=5), stratified_subset(y, 20, seed=6)
    assert np.array_equal(a, b), "the same seed must give the same subset: one np.random.default_rng(seed)."
    assert not np.array_equal(a, c), "a different seed should give a different subset."


def test_rare_class_is_kept():
    y = np.array([0] * 99 + [1])
    idx = np.asarray(stratified_subset(y, 10, seed=0))
    assert 99 in idx.tolist(), "every class must be present (at least one example): max(1, ...)."


def test_bad_n_raises():
    with pytest.raises(ValueError):
        stratified_subset(np.array([0, 1, 0]), 4, seed=0)
    with pytest.raises(ValueError):
        stratified_subset(np.array([0, 1, 0]), 0, seed=0)
