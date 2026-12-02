import numpy as np
from sklearn.linear_model import LinearRegression

from conftest import SpyModel
from solution import fit_and_predict


def test_matches_manual_fit_predict(data):
    Xa, ya, Xb = data
    got = fit_and_predict(LinearRegression(), Xa, ya, Xb)
    want = LinearRegression().fit(Xa, ya).predict(Xb)
    assert got is not None and np.shape(got) == (len(Xb),), "return one prediction per test row (a 1-D array)."
    np.testing.assert_allclose(got, want, err_msg="predictions differ from LinearRegression().fit(train).predict(test): call fit on the training rows, then predict on the test rows.")


def test_fit_once_on_training_rows_only(data):
    Xa, ya, Xb = data
    spy = SpyModel()
    fit_and_predict(spy, Xa, ya, Xb)
    assert spy.fit_sizes == [len(Xa)], f"fit must be called exactly once, with the {len(Xa)} training rows (it was called with {spy.fit_sizes})."
    assert spy.predict_sizes == [len(Xb)], f"predict must be called once on the {len(Xb)} test rows (it was called with {spy.predict_sizes})."


def test_the_model_passed_in_is_the_one_fitted(data):
    Xa, ya, Xb = data
    model = LinearRegression()
    fit_and_predict(model, Xa, ya, Xb)
    assert hasattr(model, "coef_"), "use the model you were given (do not build a new one): it must be fitted afterwards."
