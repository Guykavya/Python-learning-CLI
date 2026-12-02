import numpy as np
import pytest
from sklearn.preprocessing import MinMaxScaler, RobustScaler, StandardScaler

from solution import scale

MANUAL = {"standard": StandardScaler, "minmax": MinMaxScaler, "robust": RobustScaler}


@pytest.fixture
def arrays(cars):
    X = cars[["year", "owners"]].to_numpy(dtype=float)
    return X[:900], X[900:]


@pytest.mark.parametrize("kind", ["standard", "minmax", "robust"])
def test_matches_the_manual_scaler(arrays, kind):
    Xa, Xb = arrays
    a, b = scale(Xa, Xb, kind)
    s = MANUAL[kind]().fit(Xa)
    np.testing.assert_allclose(a, s.transform(Xa), err_msg=f"{kind}: the training part must be scaled with numbers learned from the training rows.")
    np.testing.assert_allclose(b, s.transform(Xb), err_msg=f"{kind}: the test part must use the TRAINING numbers, not its own.")


def test_test_rows_never_change_the_scaling(arrays):
    Xa, Xb = arrays
    wild = Xb.copy()
    wild[:, 0] += 1000.0
    a1, _ = scale(Xa, Xb, "standard")
    a2, _ = scale(Xa, wild, "standard")
    np.testing.assert_allclose(a1, a2, err_msg="the scaled TRAINING rows changed when only the test rows changed: you fitted on the test rows (or on both).")


def test_standard_train_has_mean_zero_but_test_does_not(arrays):
    Xa, Xb = arrays
    a, b = scale(Xa, Xb + 5.0, "standard")
    assert abs(a.mean(axis=0)).max() < 1e-9, "the scaled training columns should have mean 0."
    assert b.mean(axis=0).max() > 1.0, "a shifted test set must stay shifted after scaling with the training numbers (do not refit on test)."


def test_minmax_does_not_clip():
    a, b = scale(np.array([[1.0], [3.0]]), np.array([[5.0], [-1.0]]), "minmax")
    np.testing.assert_allclose(b.ravel(), [2.0, -1.0], err_msg="values outside the training range map outside [0, 1]: do not clip.")


def test_unknown_kind():
    with pytest.raises(ValueError):
        scale(np.zeros((3, 1)), np.zeros((2, 1)), "log")
