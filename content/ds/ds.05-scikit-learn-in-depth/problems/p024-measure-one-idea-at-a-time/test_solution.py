import numpy as np
from sklearn.model_selection import cross_val_score

from conftest import CALLS, make_model
from solution import ablation


def manual(table, folds, **flags):
    X, y = table
    return float(-cross_val_score(make_model(**flags), X, y, cv=folds, scoring="neg_mean_absolute_error").mean())


def test_keys_order_and_values(table, folds):
    X, y = table
    got = ablation(make_model, X, y, ["brand", "fuel", "text"], folds)
    assert list(got) == ["base", "brand", "fuel", "text"], f"first key 'base', then the switches in the given order; got {list(got)}."
    want = {"base": manual(table, folds), "brand": manual(table, folds, brand=True),
            "fuel": manual(table, folds, fuel=True), "text": manual(table, folds, text=True)}
    for k in want:
        assert abs(got[k] - want[k]) < 1e-9, f"{k}: expected {want[k]:.6f} (MAE over the SAME folds that were passed in), got {got[k]:.6f}. Positive MAE, mean of the folds, cv=folds."


def test_each_idea_alone_and_one_fresh_model_per_row(table, folds):
    X, y = table
    CALLS.clear()
    ablation(make_model, X, y, ["brand", "text"], folds)
    assert CALLS == [{}, {"brand": True}, {"text": True}], f"call make_model() once for the base and once per switch, with only that switch on; calls were {CALLS}."


def test_same_folds_matter(table, folds):
    X, y = table
    other = list(__import__("sklearn.model_selection", fromlist=["KFold"]).KFold(4, shuffle=True, random_state=99).split(X))
    a = ablation(make_model, X, y, ["brand"], folds)["base"]
    b = ablation(make_model, X, y, ["brand"], other)["base"]
    assert abs(a - b) > 1e-6, "sanity check of the test itself: different folds give different scores."
    assert abs(a - manual(table, folds)) < 1e-9, "you must use the folds you were given, not your own."


def test_the_strong_idea_wins(table, folds):
    X, y = table
    got = ablation(make_model, X, y, ["brand", "fuel"], folds)
    assert got["brand"] < got["base"], "brand is a strong price signal: the error with it must be lower than the base."
    assert all(v > 0 for v in got.values()), "report MAE as a positive number (not the negative score scikit-learn returns)."
