import datetime as dt

import polars as pl
import pyarrow.parquet as pq
from polars.testing import assert_frame_equal

from solution import roundtrip


def frame():
    return pl.DataFrame(
        {
            "day": [dt.date(2026, 1, 5), None, dt.date(2026, 3, 1), dt.date(2026, 3, 2)],
            "qty": [3, None, 7, 0],
            "name": ["a", "b", None, ""],
            "price": [1.5, 2.25, None, 0.0],
        }
    )


def test_file_is_written(tmp_path):
    path = tmp_path / "x.parquet"
    roundtrip(frame(), path)
    assert path.exists(), "No file at the path: call df.write_parquet(path) before reading."
    assert pq.read_metadata(path).num_rows == 4, "The Parquet file must hold the 4 rows of the frame."


def test_values_and_nulls_survive(tmp_path):
    df = frame()
    back = roundtrip(df, tmp_path / "x.parquet")
    assert back.to_dicts() == df.to_dicts(), (
        "The values changed in the round trip. Nulls must stay null (None), and the empty string must stay '' (it is not null)."
    )


def test_dtypes_survive(tmp_path):
    back = roundtrip(frame(), tmp_path / "x.parquet")
    assert back.schema == {"day": pl.Date, "qty": pl.Int64, "name": pl.String, "price": pl.Float64}, (
        "Parquet stores the types: Date, Int64, String, Float64 must come back. Did you go through a CSV?"
    )


def test_frame_equal(tmp_path):
    df = frame()
    assert_frame_equal(roundtrip(df, tmp_path / "x.parquet"), df)


def test_result_is_a_dataframe_read_from_the_file(tmp_path):
    back = roundtrip(frame(), tmp_path / "x.parquet")
    assert isinstance(back, pl.DataFrame), "Return an eager DataFrame (read_parquet), not a LazyFrame."
    df2 = pl.DataFrame({"a": [1, 2]})
    path = tmp_path / "y.parquet"
    roundtrip(df2, path)
    assert pl.read_parquet(path)["a"].to_list() == [1, 2], "The file must contain the data of the frame that was passed in."
