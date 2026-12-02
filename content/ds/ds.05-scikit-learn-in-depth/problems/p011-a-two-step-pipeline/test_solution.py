import numpy as np
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler

from solution import make_ridge_pipeline


def data(cars):
    X = cars[["year", "owners"]].to_numpy(dtype=float)
    return X[:900], cars["price_lakh"].to_numpy()[:900], X[900:]


def test_two_steps_in_order():
    p = make_ridge_pipeline(1.0)
    assert hasattr(p, "steps") and len(p.steps) == 2, "a Pipeline with exactly two steps: scaler, then model."
    assert isinstance(p.steps[0][1], StandardScaler), "the first step must be a StandardScaler."
    assert isinstance(p.steps[1][1], Ridge), "the last step must be the Ridge model."
    assert p.steps[1][1].alpha == 1.0, "Ridge must get the alpha you were given."


def test_alpha_is_passed_on():
    assert make_ridge_pipeline(7.5).steps[-1][1].alpha == 7.5, "the alpha argument belongs to Ridge."


def test_is_unfitted():
    p = make_ridge_pipeline(1.0)
    assert not hasattr(p.steps[-1][1], "coef_"), "return the pipeline unfitted: the caller decides what to fit it on."


def test_equals_the_manual_version(cars):
    Xa, ya, Xb = data(cars)
    got = make_ridge_pipeline(3.0).fit(Xa, ya).predict(Xb)
    s = StandardScaler().fit(Xa)
    want = Ridge(alpha=3.0).fit(s.transform(Xa), ya).predict(s.transform(Xb))
    np.testing.assert_allclose(got, want, rtol=1e-10, err_msg="predictions differ from scale-then-ridge by hand: check the order of the steps.")
