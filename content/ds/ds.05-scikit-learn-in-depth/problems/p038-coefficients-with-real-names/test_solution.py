import numpy as np
import pandas as pd

from solution import named_coefficients


def test_names_values_and_order(fitted):
    pipe, X, y = fitted
    got = named_coefficients(pipe)
    assert isinstance(got, pd.Series), "return a pandas Series."
    names = list(pipe[:-1].get_feature_names_out())
    assert set(got.index) == set(names) and len(got) == len(names), "the index must be the names of the processed columns, one per coefficient."
    for n, c in zip(names, pipe[-1].coef_):
        assert got[n] == c, f"{n}: the value must be the coefficient of that column (do not mix up the order of names and coefficients)."


def test_sorted_by_absolute_value(fitted):
    pipe, X, y = fitted
    got = named_coefficients(pipe)
    a = got.abs().to_numpy()
    assert (np.diff(a) <= 1e-12).all(), "sort by absolute size, largest first (a coefficient of -5 comes before +3)."
    assert any(v < 0 for v in got.values), "keep the signs: do not return absolute values."
