import numpy as np

from solution import feature_names


def test_names_match_the_coefficients(fitted):
    pipe, cars = fitted
    names = feature_names(pipe)
    assert isinstance(names, list), "return a plain list of strings."
    assert len(names) == len(pipe[-1].coef_), f"one name per model coefficient: {len(pipe[-1].coef_)} expected, got {len(names)}."


def test_names_have_branch_prefixes(fitted):
    pipe, cars = fitted
    names = feature_names(pipe)
    assert names[:2] == ["num__year", "num__owners"], "numeric columns first, prefixed with the branch name."
    assert "cat__fuel_diesel" in names and "cat__transmission_manual" in names, "one-hot columns are named branch__column_level."


def test_uses_the_fitted_preprocessing_not_a_guess(fitted):
    pipe, cars = fitted
    assert feature_names(pipe) == list(pipe[:-1].get_feature_names_out()), "feature_names must come from the FITTED preprocessing: pipe[:-1].get_feature_names_out(), as a list."
    assert all(isinstance(n, str) for n in feature_names(pipe)), "names must be strings, not NumPy objects."
