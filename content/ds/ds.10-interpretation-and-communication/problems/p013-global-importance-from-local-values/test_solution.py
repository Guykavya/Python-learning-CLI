import numpy as np
import pandas as pd

from solution import shap_importance


def test_hand_example():
    s = shap_importance(np.array([[1, -2, 0], [-1, 2, 0.5]]), ["a", "b", "c"])
    assert isinstance(s, pd.Series) and s.name == "mean |phi|", "return a pandas Series named 'mean |phi|' (the mean absolute Shapley value per feature)."
    assert list(s.index) == ["b", "a", "c"] and np.allclose(s.to_numpy(), [2.0, 1.0, 0.25]), f"mean of |phi| per feature, largest first: got {s.to_dict()}."


def test_signs_must_not_cancel():
    PHI = np.array([[1.0, 0.1]] * 50 + [[-1.0, 0.1]] * 50)
    s = shap_importance(PHI, ["swings", "steady"])
    assert abs(s["swings"] - 1.0) < 1e-12 and s.index[0] == "swings", "a feature that pushes half the borrowers up and half down is important: take the mean of the absolute values."


def test_on_a_known_linear_rule_the_scale_of_the_data_matters_as_much_as_the_weight():
    r = np.random.default_rng(0)
    w = np.array([3.0, -1.0, 0.2, 0.0])
    sd = np.array([1.0, 4.0, 1.0, 1.0])
    X = r.normal(size=(500, 4)) * sd
    PHI = w * (X - X.mean(axis=0))                      # exact Shapley values of a linear model
    s = shap_importance(PHI, ["a", "b", "c", "dummy"])
    assert list(s.index) == ["b", "a", "c", "dummy"], f"|w| * sd is 3, 4, 0.2, 0: the feature with the smaller weight but the wider spread comes first, got {list(s.index)}."
    assert np.allclose(s.to_numpy(), np.abs(PHI).mean(axis=0)[[1, 0, 2, 3]]) and s["dummy"] == 0.0, "importance = mean of |phi| per column, sorted from large to small, with a dummy feature at exactly 0."


def test_accepts_lists_and_keeps_all_names():
    s = shap_importance([[0.0, 3.0], [0.0, -3.0]], ["x", "y"])
    assert list(s.index) == ["y", "x"] and len(s) == 2, "plain lists must work too, and every feature name must be kept, sorted by importance."
