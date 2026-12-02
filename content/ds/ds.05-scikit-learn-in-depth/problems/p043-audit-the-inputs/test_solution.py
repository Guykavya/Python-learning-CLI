import pandas as pd

from conftest import KINDS
from solution import audit_inputs


def test_a_good_table_is_ok_even_when_reordered(fitted):
    model, X = fitted
    r = audit_inputs(model, X[["brand", "mileage_km", "year"]].head(5), KINDS)
    assert r == {"missing": [], "unexpected": [], "wrong_kind": [], "ok": True}, f"a table with the same columns in another order is fine; got {r}."


def test_missing_and_unexpected_columns(fitted):
    model, X = fitted
    new = X.head(5).drop(columns=["year"]).assign(colour="red", doors=4)
    r = audit_inputs(model, new, KINDS)
    assert r["missing"] == ["year"], f"missing: training columns absent from the table; got {r['missing']}."
    assert r["unexpected"] == ["colour", "doors"], f"unexpected: new columns, in the table's order; got {r['unexpected']}."
    assert r["wrong_kind"] == [] and r["ok"] is False, "no wrong kinds here, but ok must be False because columns are missing or unexpected."


def test_wrong_kind_numbers_as_text_and_text_as_numbers(fitted):
    model, X = fitted
    new = X.head(4).copy()
    new["mileage_km"] = ["46,100", "12,000", "9,500", "70,000"]
    new["brand"] = [1, 2, 3, 4]
    r = audit_inputs(model, new, KINDS)
    assert r["wrong_kind"] == ["mileage_km", "brand"], f"mileage_km arrived as text and brand as numbers; report them in TRAINING order; got {r['wrong_kind']}."
    assert r["ok"] is False, "ok must be False when any column has the wrong kind."


def test_booleans_are_not_numbers(fitted):
    model, X = fitted
    new = X.head(3).copy()
    new["year"] = [True, False, True]
    assert audit_inputs(model, new, KINDS)["wrong_kind"] == ["year"], "a bool column is not a number here."


def test_missing_columns_are_not_also_wrong_kind(fitted):
    model, X = fitted
    r = audit_inputs(model, X.head(3)[["brand"]], KINDS)
    assert r["missing"] == ["year", "mileage_km"] and r["wrong_kind"] == [], "only compare kinds for columns that exist in both."
