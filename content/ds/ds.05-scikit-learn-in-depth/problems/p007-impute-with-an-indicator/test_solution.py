import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer

from solution import impute


def split(cars):
    X = cars[["mileage_km", "engine_cc", "owners"]]
    return X.iloc[:800], X.iloc[800:]


def test_matches_the_manual_imputer(cars):
    Xa, Xb = split(cars)
    a, b = impute(Xa, Xb)
    imp = SimpleImputer(strategy="median", add_indicator=True).fit(Xa)
    np.testing.assert_allclose(a, imp.transform(Xa), err_msg="use SimpleImputer(strategy='median', add_indicator=True), fitted on the training rows.")
    np.testing.assert_allclose(b, imp.transform(Xb), err_msg="the test rows must be filled with the TRAIN medians.")


def test_no_missing_values_left_and_indicator_columns_added(cars):
    Xa, Xb = split(cars)
    a, b = impute(Xa, Xb)
    n_missing_cols = int(Xa.isna().any().sum())
    assert not np.isnan(a).any() and not np.isnan(b).any(), "some NaN are still in the output."
    assert a.shape[1] == Xa.shape[1] + n_missing_cols, f"expected {Xa.shape[1]} imputed columns + {n_missing_cols} indicator columns (one per column with gaps in the training data); got {a.shape[1]}."
    assert b.shape[1] == a.shape[1], "train and test must have the same columns."


def test_test_gaps_use_the_train_median():
    tr = pd.DataFrame({"m": [10.0, np.nan, 30.0, 50.0]})
    te = pd.DataFrame({"m": [np.nan, 1000.0, 2000.0]})
    a, b = impute(tr, te)
    np.testing.assert_allclose(a[:, 0], [10, 30, 30, 50], err_msg="median of 10, 30, 50 is 30: the training NaN becomes 30.")
    assert b[0, 0] == 30.0, "the missing test value must get the TRAIN median (30), not a median of the test rows."
    np.testing.assert_allclose(b[:, 1], [1, 0, 0], err_msg="the indicator is 1 exactly where the value was missing.")
