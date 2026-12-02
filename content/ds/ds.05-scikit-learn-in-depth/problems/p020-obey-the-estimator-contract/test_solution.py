import numpy as np
import pytest
from sklearn.base import clone
from sklearn.exceptions import NotFittedError

from conftest import run_check
from solution import QuantileClipper


def test_example():
    t = QuantileClipper(0.0, 0.75).fit(np.array([[1.0], [2.0], [3.0], [100.0]]))
    np.testing.assert_allclose(t.low_, [1.0], err_msg="low_ = np.quantile(X, lower, axis=0).")
    np.testing.assert_allclose(t.high_, [27.25], err_msg="high_ = np.quantile(X, upper, axis=0): one number per column.")
    np.testing.assert_allclose(t.transform(np.array([[500.0], [-5.0], [2.0]])), [[27.25], [1.0], [2.0]], err_msg="clip with the learned numbers.")


def test_learns_from_fit_only():
    rng = np.random.default_rng(0)
    A, B = rng.normal(size=(200, 3)), rng.normal(size=(50, 3)) * 100
    t = QuantileClipper().fit(A)
    low = t.low_.copy()
    t.transform(B)
    np.testing.assert_array_equal(t.low_, low, err_msg="transform must not change what fit learned.")


@pytest.mark.parametrize("check", [
    "check_no_attributes_set_in_init",
    "check_get_params_invariance",
    "check_set_params",
    "check_estimator_cloneable",
    "check_estimators_unfitted",
    "check_n_features_in",
    "check_fit_idempotent",
    "check_dict_unchanged",
    "check_transformer_general",
])
def test_scikit_learn_contract_checks(check):
    run_check(check)(QuantileClipper())


def test_fit_returns_self_and_unfitted_and_width_errors():
    t = QuantileClipper()
    with pytest.raises(NotFittedError):
        t.transform(np.zeros((2, 2)))
    X = np.arange(20.0).reshape(10, 2)
    assert t.fit(X) is t, "fit returns self."
    with pytest.raises(ValueError):
        t.transform(np.zeros((2, 3)))


def test_names_and_clone():
    t = QuantileClipper(0.1, 0.9)
    assert t.get_params() == {"lower": 0.1, "upper": 0.9}, "get_params must return exactly the constructor arguments (lower and upper): store them unchanged in __init__."
    assert not hasattr(clone(t.fit(np.arange(20.0).reshape(10, 2))), "low_"), "a clone is unfitted."
    assert list(t.get_feature_names_out()) == ["x0", "x1"], "without column names the output names are x0, x1."
