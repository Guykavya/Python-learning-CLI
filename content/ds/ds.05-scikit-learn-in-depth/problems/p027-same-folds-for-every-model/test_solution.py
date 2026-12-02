import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import cross_val_score
from sklearn.tree import DecisionTreeRegressor

from conftest import RecA, RecB
from solution import compare_models


def test_shape_columns_and_values(data):
    X, y, cv = data
    models = {"ridge": Ridge(), "tree": DecisionTreeRegressor(max_depth=3, random_state=0)}
    got = compare_models(models, X, y, cv)
    assert isinstance(got, pd.DataFrame) and got.shape == (4, 2), "one row per fold (4), one column per model (2)."
    assert list(got.columns) == ["ridge", "tree"], "columns are the model names, in the order of the dict."
    for name, m in models.items():
        want = -cross_val_score(m, X, y, cv=cv, scoring="neg_mean_absolute_error")
        np.testing.assert_allclose(got[name].to_numpy(), want, err_msg=f"{name}: fold scores must be the positive MAE of each fold of the cv you were given.")
    assert (got > 0).all().all(), "report MAE as a positive number."


def test_both_models_see_identical_folds(data):
    X, y, cv = data
    RecA.log.clear(); RecB.log.clear()
    compare_models({"a": RecA(), "b": RecB()}, X, y, cv)
    assert RecA.log == RecB.log, "the two models were fitted on different training rows: pass the SAME cv to both."
    want = [(len(tr), round(float(X[tr].sum()), 6)) for tr, _ in cv]
    assert RecA.log == want, "the training rows must be exactly the train indices of the cv pairs you were given (in order), nothing else."
