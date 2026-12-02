import numpy as np
from sklearn.base import clone
from sklearn.compose import TransformedTargetRegressor
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from solution import log_target_model


def data(cars):
    X = cars[["year", "owners"]].to_numpy(dtype=float)
    y = cars["price_lakh"].to_numpy()
    return X[:900], y[:900], X[900:]


def test_equals_manual_log_and_exp(cars):
    Xa, ya, Xb = data(cars)
    base = make_pipeline(StandardScaler(), Ridge(alpha=2.0))
    got = log_target_model(base).fit(Xa, ya).predict(Xb)
    want = np.expm1(clone(base).fit(Xa, np.log1p(ya)).predict(Xb))
    np.testing.assert_allclose(got, want, rtol=1e-9, err_msg="predictions must equal expm1(model fitted on log1p(price)): use np.log1p and np.expm1.")


def test_predictions_are_in_price_units(cars):
    Xa, ya, Xb = data(cars)
    pred = log_target_model(Ridge()).fit(Xa, ya).predict(Xb)
    assert pred.min() > 0 and 0.5 < pred.mean() / ya.mean() < 2.0, "predictions look like logs (small numbers): the inverse function must be applied by the wrapper."


def test_it_is_the_real_wrapper_and_leaves_base_unfitted(cars):
    Xa, ya, _ = data(cars)
    base = Ridge()
    model = log_target_model(base)
    assert isinstance(model, TransformedTargetRegressor), "return a TransformedTargetRegressor."
    model.fit(Xa, ya)
    assert not hasattr(base, "coef_"), "the wrapper fits a clone of base: the object you passed in must stay unfitted."
    assert hasattr(model, "regressor_"), "the fitted inner model is in regressor_."
