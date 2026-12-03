import polars as pl
import pytest

from solution import read_columns


def write(tmp_path):
    df = pl.DataFrame(
        {
            "id": [1, 2, 3],
            "country": ["DE", "FR", "DE"],
            "total": [10.0, 20.0, None],
            "note": ["x", "y", "z"],
        }
    )
    path = tmp_path / "o.parquet"
    df.write_parquet(path)
    return path


def test_only_the_asked_columns_in_the_asked_order(tmp_path):
    out = read_columns(write(tmp_path), ["total", "id"])
    assert out.columns == ["total", "id"], "Return exactly the asked columns, in the asked order: use read_parquet(path, columns=columns)."
    assert out.to_dict(as_series=False) == {"total": [10.0, 20.0, None], "id": [1, 2, 3]}, "The values must come through unchanged, nulls included."


def test_single_column(tmp_path):
    out = read_columns(write(tmp_path), ["country"])
    assert out.to_dict(as_series=False) == {"country": ["DE", "FR", "DE"]}, "A one-column list gives a one-column frame."


def test_unknown_column_raises_value_error_with_name(tmp_path):
    with pytest.raises(ValueError) as info:
        read_columns(write(tmp_path), ["id", "oops"])
    assert "oops" in str(info.value), "The error message must contain the missing column name (oops)."


def test_all_missing_names_are_reported(tmp_path):
    with pytest.raises(ValueError) as info:
        read_columns(write(tmp_path), ["zzz", "id", "yyy"])
    text = str(info.value)
    assert "zzz" in text and "yyy" in text, "List every missing name in the message, not just the first."


def test_unknown_error_is_not_polars_error(tmp_path):
    try:
        read_columns(write(tmp_path), ["nope"])
    except ValueError:
        return
    except Exception as e:  # noqa: BLE001
        pytest.fail("Raised %s instead of ValueError: catch pl.exceptions.ColumnNotFoundError and raise ValueError." % type(e).__name__)
    pytest.fail("No exception for an unknown column.")
