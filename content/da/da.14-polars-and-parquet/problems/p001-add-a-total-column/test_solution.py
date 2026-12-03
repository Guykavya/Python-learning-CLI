import polars as pl

from solution import add_total


def frame():
    return pl.DataFrame(
        {"item": ["a", "b", "c", "d"], "price": [2.5, 4.0, None, 1.0], "qty": [2, 3, 1, None]}
    )


def test_total_column_is_last_and_original_columns_kept():
    out = add_total(frame())
    assert out.columns == ["item", "price", "qty", "total"], (
        "Expected the columns item, price, qty, total in that order. Use with_columns (keeps the others), not select."
    )


def test_total_values_and_nulls():
    out = add_total(frame())
    assert out["total"].to_list() == [5.0, 12.0, None, None], (
        "total must be price * qty per row, and null when price or qty is null. Check the expression and .alias('total')."
    )


def test_original_columns_unchanged():
    out = add_total(frame())
    assert out["price"].to_list() == [2.5, 4.0, None, 1.0], (
        "The price column changed: did you forget .alias('total') so the result replaced price?"
    )
    assert out["item"].to_list() == ["a", "b", "c", "d"], "The item column must come through untouched."


def test_integer_inputs_give_integer_total():
    df = pl.DataFrame({"price": [2, 3], "qty": [4, 5]})
    out = add_total(df)
    assert out["total"].to_list() == [8, 15], "2*4 and 3*5 expected."
    assert out.schema["total"] == pl.Int64, "Int64 times Int64 stays Int64: do not cast the result to float."


def test_input_not_mutated():
    df = frame()
    add_total(df)
    assert df.columns == ["item", "price", "qty"], (
        "The input frame gained a column. Polars verbs return a new frame; return it, do not try to change df."
    )


def test_empty_frame():
    df = pl.DataFrame({"price": pl.Series([], dtype=pl.Float64), "qty": pl.Series([], dtype=pl.Int64)})
    out = add_total(df)
    assert out.height == 0 and out.columns == ["price", "qty", "total"], "An empty frame should still get the total column."
