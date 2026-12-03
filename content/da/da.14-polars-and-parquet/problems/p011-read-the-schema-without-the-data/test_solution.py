import datetime as dt

import polars as pl
import pytest

from solution import parquet_schema


def write(tmp_path):
    df = pl.DataFrame(
        {
            "id": [1, 2, None],
            "name": ["a", None, "c"],
            "score": [1.5, None, 2.0],
            "day": [dt.date(2026, 1, 1), None, dt.date(2026, 1, 3)],
        }
    )
    path = tmp_path / "a.parquet"
    df.write_parquet(path)
    return path


def test_schema_text(tmp_path):
    got = parquet_schema(write(tmp_path))
    assert got == {"id": "int64", "name": "large_string", "score": "double", "day": "date32[day]"}, (
        "Expected a dict name -> str(arrow type): int64, large_string, double, date32[day]. "
        "Use pq.read_schema(path) and str(field.type)."
    )


def test_file_order_kept(tmp_path):
    assert list(parquet_schema(write(tmp_path))) == ["id", "name", "score", "day"], "Keep the columns in the order of the file."


def test_works_when_data_pages_are_damaged(tmp_path):
    path = write(tmp_path)
    raw = bytearray(path.read_bytes())
    for i in range(4, 40):  # the first column chunk: after the 4-byte magic number
        raw[i] = 0
    bad = tmp_path / "bad.parquet"
    bad.write_bytes(bytes(raw))
    with pytest.raises(Exception):
        pl.read_parquet(bad)  # sanity: reading the data really fails
    got = parquet_schema(bad)
    assert list(got) == ["id", "name", "score", "day"], (
        "The data of this file is damaged but its footer is fine. Reading the whole file fails; "
        "read only the footer with pyarrow.parquet.read_schema."
    )


def test_values_are_text(tmp_path):
    got = parquet_schema(write(tmp_path))
    assert all(type(v) is str for v in got.values()), "Each type must be text: str(field.type), not a pyarrow object."
