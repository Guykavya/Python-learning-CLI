import datetime as dt

import polars as pl

from solution import weekly_counts


def frame():
    return pl.DataFrame(
        {
            "ordered": [
                "2026-01-11",  # Sunday of the week of 2026-01-05
                "2026-01-05",  # Monday
                "oops",
                "2026-01-07",
                None,
                "2026-01-12",  # next Monday
                "2026-02-30",  # not a real date
                "2026-01-04",  # Sunday of the week of 2025-12-29
            ]
        }
    )


def test_columns():
    out = weekly_counts(frame())
    assert out.columns == ["week", "orders"], "Return the columns week and orders, in that order."


def test_counts_per_monday_sorted():
    out = weekly_counts(frame())
    assert out.to_dicts() == [
        {"week": dt.date(2025, 12, 29), "orders": 1},
        {"week": dt.date(2026, 1, 5), "orders": 3},
        {"week": dt.date(2026, 1, 12), "orders": 1},
    ], (
        "Expected weeks 2025-12-29 (1), 2026-01-05 (3: the 5th, 7th and Sunday 11th) and 2026-01-12 (1). "
        "Weeks start on Monday (dt.truncate('1w')); the result must be sorted by week."
    )


def test_bad_dates_are_not_counted_and_do_not_raise():
    out = weekly_counts(frame())
    assert out["orders"].sum() == 5, (
        "8 rows, but 'oops', None and '2026-02-30' are not valid dates: only 5 are counted. "
        "Use strict=False and drop the null weeks."
    )
    assert out["week"].null_count() == 0, "A null week means you counted the bad dates as a group: drop_nulls() before grouping."


def test_week_is_a_date_column():
    out = weekly_counts(frame())
    assert out.schema["week"] == pl.Date, "week must be a Date column (parse the text with str.to_date first)."


def test_all_bad_gives_empty_result_and_input_unchanged():
    df = pl.DataFrame({"ordered": ["x", None]})
    assert weekly_counts(df).height == 0, "No valid date at all: the result has no rows."
    assert df["ordered"].to_list() == ["x", None], "The input must stay as text."
