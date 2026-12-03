import polars as pl

from solution import null_report

NAN = float("nan")


def frame():
    return pl.DataFrame(
        {
            "id": [1, 2, None, 4],
            "score": [1.0, NAN, None, NAN],
            "name": [None, "a", "b", None],
            "ratio": [0.5, 0.25, 1.0, 2.0],
        }
    )


def test_nulls_counted_for_every_column():
    got = null_report(frame())["nulls"]
    assert got == {"id": 1, "score": 1, "name": 2, "ratio": 0}, (
        "nulls must list every column. score has ONE null (the None); its two NaN values are not nulls."
    )


def test_nans_only_for_float_columns():
    got = null_report(frame())["nans"]
    assert got == {"score": 2, "ratio": 0}, (
        "nans must list the float columns only (score and ratio): id is Int64 and name is String, so leave them out. "
        "score has two NaN values; the null row is not a NaN."
    )


def test_plain_python_ints():
    rep = null_report(frame())
    for part in ("nulls", "nans"):
        for name, value in rep[part].items():
            assert type(value) is int, "The count for %s in %s is a %s: wrap it with int(...)." % (name, part, type(value).__name__)


def test_no_missing_values_at_all():
    df = pl.DataFrame({"a": [1.0, 2.0], "b": ["x", "y"]})
    assert null_report(df) == {"nulls": {"a": 0, "b": 0}, "nans": {"a": 0}}, (
        "A clean frame should report zeros: nulls for a and b, nans only for the float column a."
    )


def test_input_not_mutated():
    df = frame()
    null_report(df)
    assert df["score"].null_count() == 1 and df["score"].is_nan().sum() == 2, (
        "Do not fill or replace values in the input: only count."
    )
