import numpy as np
import pandas as pd
from sklearn.inspection import partial_dependence

from solution import pd_curve


def test_equals_the_library(fitted):
    pipe, X, y = fitted
    grid = np.array([2008.0, 2012.0, 2016.0, 2020.0, 2023.0])
    got = pd_curve(pipe, X, "year", grid)
    Xf = X.astype({"year": float, "owners": float})          # partial_dependence refuses integer columns
    want = partial_dependence(pipe, Xf, ["year"], custom_values={"year": grid}, kind="average")["average"][0]
    np.testing.assert_allclose(got, want, rtol=1e-9, err_msg="average the predictions over ALL rows after setting the column to the grid value in every row.")


def test_works_for_a_categorical_feature(fitted):
    pipe, X, y = fitted
    got = pd_curve(pipe, X, "brand", ["Maruti", "BMW"])
    assert got.shape == (2,) and got[1] > got[0] + 5, "setting every car to BMW must raise the average predicted price a lot."


def test_returns_an_array_and_leaves_x_alone(fitted):
    pipe, X, y = fitted
    before = X.copy()
    got = pd_curve(pipe, X, "mileage_km", [10000.0, 100000.0])
    assert isinstance(got, np.ndarray) and got.shape == (2,), "return a NumPy array with one value per grid point."
    assert got[0] > got[1], "higher mileage lowers the price: the curve must go down."
    pd.testing.assert_frame_equal(X, before, obj="the table you were given")
