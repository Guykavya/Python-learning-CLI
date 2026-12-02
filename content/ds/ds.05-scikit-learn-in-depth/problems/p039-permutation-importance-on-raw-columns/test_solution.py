import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance

from solution import raw_importance


def test_index_is_the_raw_columns_sorted(planted):
    pipe, X, y = planted
    got = raw_importance(pipe, X, y, seed=0)
    assert isinstance(got, pd.Series), "return a pandas Series."
    assert set(got.index) == set(X.columns), f"the index must be the RAW columns {list(X.columns)} (not the one-hot columns); got {list(got.index)}."
    assert (np.diff(got.to_numpy()) <= 1e-12).all(), "sort from largest to smallest."


def test_matches_the_library_call_with_the_same_seed(planted):
    pipe, X, y = planted
    want = permutation_importance(pipe, X, y, n_repeats=5, random_state=7, scoring="neg_mean_absolute_error").importances_mean
    got = raw_importance(pipe, X, y, seed=7)
    np.testing.assert_allclose(got.reindex(X.columns).to_numpy(), want, rtol=1e-9, err_msg="use n_repeats=5, scoring='neg_mean_absolute_error', random_state=seed on the whole pipeline.")


def test_planted_truth(planted):
    pipe, X, y = planted
    got = raw_importance(pipe, X, y, seed=0)
    assert got.index[0] == "strong", f"the column with the biggest true effect must come first; got {got.index[0]!r}."
    assert got["strong"] > got["grp"] > got["mid"] > abs(got["noise"]), "true effects: strong (5.0) > grp (up to 4.0 steps) > mid (1.0) > noise (0)."
    assert abs(got["noise"]) < 0.05 * got["strong"], "a column with no effect must have importance near 0."


def test_the_table_is_not_changed(planted):
    pipe, X, y = planted
    before = X.copy()
    raw_importance(pipe, X, y, seed=0)
    pd.testing.assert_frame_equal(X, before, obj="X_test")
