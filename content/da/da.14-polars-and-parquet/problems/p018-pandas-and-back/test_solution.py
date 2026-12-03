import datetime as dt

import polars as pl

from solution import via_pandas


def frame():
    return pl.DataFrame(
        {
            "a": [1, 2, 3],
            "b": [1, None, 3],
            "c": [1.5, None, 3.0],
            "d": [dt.date(2026, 1, 1), None, dt.date(2026, 1, 3)],
            "e": ["x", "y", "z"],
            "f": [True, False, True],
        }
    )


def test_changed_columns():
    back, changed = via_pandas(frame())
    assert changed == ["b", "d"], (
        "Only b (Int64 with a null becomes Float64) and d (Date becomes Datetime) change type. "
        "Compare df.schema[name] with back.schema[name] for each column, in df's column order."
    )


def test_int_without_null_stays_int():
    back, _ = via_pandas(frame())
    assert back.schema["a"] == pl.Int64, "a has no null: pandas keeps int64, so it comes back Int64."


def test_int_with_null_becomes_float_and_null_stays_null():
    back, _ = via_pandas(frame())
    assert back.schema["b"] == pl.Float64, "b had a null: pandas makes it float64, so it comes back Float64."
    assert back["b"].to_list() == [1.0, None, 3.0], "The missing value must come back as null (None), not NaN."


def test_float_null_is_null_not_nan():
    back, _ = via_pandas(frame())
    assert back["c"].null_count() == 1 and back["c"].is_nan().sum() == 0, (
        "from_pandas turns NaN into null: c must have one null and no NaN."
    )


def test_date_becomes_datetime_with_same_days():
    back, _ = via_pandas(frame())
    assert isinstance(back.schema["d"], pl.Datetime), "The Date column comes back as a Datetime column."
    assert back["d"].dt.date().to_list() == [dt.date(2026, 1, 1), None, dt.date(2026, 1, 3)], "The calendar days must be the same."


def test_not_hard_coded_and_unchanged_frame_gives_empty_list():
    clean = pl.DataFrame({"x": [1, 2], "y": ["p", "q"]})
    back, changed = via_pandas(clean)
    assert changed == [], "Nothing changes for a clean Int64 and String frame: return an empty list, computed from the schemas."
    other = pl.DataFrame({"k": [1, None], "m": [dt.date(2026, 5, 1), dt.date(2026, 5, 2)], "z": [1, 2]})
    assert via_pandas(other)[1] == ["k", "m"], "Compute the list from the schemas of the given frame; do not hard-code names."


def test_input_not_mutated():
    df = frame()
    via_pandas(df)
    assert df.schema["b"] == pl.Int64 and df.schema["d"] == pl.Date, "The input must keep its own types."
