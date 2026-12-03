import polars as pl

from solution import big_orders


def frame():
    return pl.DataFrame(
        {
            "order_id": [1, 2, 3, 4, 5, 6],
            "country": ["DE", "FR", "DE", "ES", "FR", "DE"],
            "total": [50.0, 80.0, None, 90.0, 60.0, 61.5],
        }
    )


def test_example_from_statement():
    df = pl.DataFrame({"order_id": [1, 2, 3, 4], "country": ["DE", "FR", "DE", "ES"], "total": [50.0, 80.0, None, 90.0]})
    out = big_orders(df, 60.0, ["DE", "FR"])
    assert out.to_dict(as_series=False) == {"order_id": [2], "country": ["FR"], "total": [80.0]}, (
        "Expected only order 2: total >= 60 AND country in DE/FR. Order 4 is ES, order 3 has a null total."
    )


def test_both_conditions_and_order():
    out = big_orders(frame(), 60.0, ["DE", "FR"])
    assert out["order_id"].to_list() == [2, 5, 6], (
        "Expected orders 2, 5, 6 in the original order. Order 5 has total exactly 60.0 and must stay (>=, not >)."
    )


def test_only_total_condition_matters_when_all_countries_allowed():
    out = big_orders(frame(), 85.0, ["DE", "FR", "ES"])
    assert out["order_id"].to_list() == [4], "Only order 4 (90.0) reaches 85. Did you combine with | instead of &?"


def test_null_total_never_kept():
    out = big_orders(frame(), 0.0, ["DE"])
    assert 3 not in out["order_id"].to_list(), "Order 3 has a null total: a comparison with null is not True, so drop it."
    assert out["order_id"].to_list() == [1, 6], "With min 0 and country DE the kept orders are 1 and 6."


def test_no_match_gives_empty_frame_with_all_columns():
    out = big_orders(frame(), 1000.0, ["DE"])
    assert out.height == 0, "Nothing reaches 1000, the result must be empty."
    assert out.columns == ["order_id", "country", "total"], "Keep every column even when no row matches."


def test_input_not_mutated():
    df = frame()
    big_orders(df, 60.0, ["DE"])
    assert df.height == 6, "The input lost rows: filter returns a new frame, do not try to change df in place."
