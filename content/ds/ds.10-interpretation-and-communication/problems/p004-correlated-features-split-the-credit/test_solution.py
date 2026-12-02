import numpy as np
import pandas as pd
import pytest
from sklearn.ensemble import RandomForestClassifier

from solution import grouped_permutation_importance


def data(n=3000, seed=0):
    r = np.random.default_rng(seed)
    a = r.normal(size=n)
    X = pd.DataFrame({"a": a, "b": a + r.normal(0, 0.15, n), "c": r.normal(size=n), "d": r.normal(size=n)})   # b is a noisy copy of a; d is noise
    y = (r.random(n) < 1 / (1 + np.exp(-(2.0 * a + 1.0 * X["c"])))).astype(int)
    return X, y


@pytest.fixture(scope="module")
def world():
    X, y = data()
    Xtr, Xte, ytr, yte = X.iloc[:2000], X.iloc[2000:].reset_index(drop=True), y[:2000], y[2000:]
    rf = RandomForestClassifier(n_estimators=100, min_samples_leaf=10, random_state=0, n_jobs=1).fit(Xtr, ytr)
    return rf, Xte, yte


class OnlyA:
    def predict_proba(self, d):
        p = 1 / (1 + np.exp(-2 * d["a"].to_numpy()))
        return np.column_stack([1 - p, p])


def test_shape_and_names(world):
    rf, X, y = world
    out = grouped_permutation_importance(rf, X, y, {"a": ["a"], "c": ["c"], "a + b": ["a", "b"]}, n_repeats=4)
    assert list(out.index) == ["a", "c", "a + b"] and list(out.columns) == ["mean AUC drop", "std"], "one row per group, columns 'mean AUC drop' and 'std'."


def test_a_group_of_correlated_copies_matters_more_than_either_copy(world):
    rf, X, y = world
    groups = {"a": ["a"], "b": ["b"], "a + b": ["a", "b"], "c": ["c"], "d": ["d"]}
    out = grouped_permutation_importance(rf, X, y, groups, n_repeats=8, seed=0)
    drop = out["mean AUC drop"]
    assert drop["a + b"] > 1.5 * max(drop["a"], drop["b"]), f"shuffled together the pair costs far more than either copy alone: a {drop['a']:.3f}, b {drop['b']:.3f}, a+b {drop['a + b']:.3f}."
    assert drop["a + b"] > drop["c"] > 0.02, "the pair (weight 2) matters more than c (weight 1)."
    assert abs(drop["d"]) < 0.01, "a pure-noise column has an importance of about 0."
    assert (out["std"] >= 0).all() and (out["std"] < 0.03).all(), "the std column must be non-negative and small (below 0.03): it is the spread of the AUC drop over the repeats."


def test_the_group_is_shuffled_with_one_row_order():
    # a model that uses only column a: shuffling {a, b} together with the same generator draws the same permutations as shuffling {a} alone
    r = np.random.default_rng(5)
    X = pd.DataFrame({"a": r.normal(size=500), "b": r.normal(size=500)})
    y = (r.random(500) < 1 / (1 + np.exp(-2 * X["a"]))).astype(int)
    one = grouped_permutation_importance(OnlyA(), X, y, {"g": ["a"]}, n_repeats=5, seed=3)
    two = grouped_permutation_importance(OnlyA(), X, y, {"g": ["a", "b"]}, n_repeats=5, seed=3)
    assert abs(one.loc["g", "mean AUC drop"] - two.loc["g", "mean AUC drop"]) < 1e-12, "draw ONE permutation per repeat and apply it to every column of the group."
    assert one.loc["g", "mean AUC drop"] > 0.15, "the group must show a clear importance (AUC drop above 0.15) when the model really uses column a."


def test_reproducible_and_does_not_change_the_data(world):
    rf, X, y = world
    before = X.copy()
    g = {"a + b": ["a", "b"], "c": ["c"]}
    r1 = grouped_permutation_importance(rf, X, y, g, n_repeats=3, seed=7)
    r2 = grouped_permutation_importance(rf, X, y, g, n_repeats=3, seed=7)
    r3 = grouped_permutation_importance(rf, X, y, g, n_repeats=3, seed=8)
    assert r1.equals(r2) and not r1.equals(r3), "same seed, same numbers; a different seed shuffles differently."
    assert X.equals(before), "work on a copy: never shuffle the caller's data in place."
