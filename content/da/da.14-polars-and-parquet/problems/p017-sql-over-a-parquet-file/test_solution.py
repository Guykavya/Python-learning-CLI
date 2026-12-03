import polars as pl
from polars.testing import assert_frame_equal

from solution import sql_totals


def write(tmp_path):
    countries = ["DE", "FR", "ES", "DE", "FR", "ES", "DE", "FR", "NL"]
    totals = [10.0, 5.0, 8.0, 20.0, None, 0.1, 2.5, 9.25, 100.0]
    df = pl.DataFrame({"country": countries * 20, "total": totals * 20})
    path = tmp_path / "shop.parquet"
    df.write_parquet(path)
    return path


def polars_version(path, min_total):
    return (
        pl.scan_parquet(path)
        .filter(pl.col("total") >= min_total)
        .group_by("country")
        .agg(pl.col("total").sum().alias("revenue"), pl.len().alias("orders"))
        .sort("country")
        .collect()
    )


def test_returns_polars_frame_with_columns(tmp_path):
    out = sql_totals(write(tmp_path), 8.0)
    assert isinstance(out, pl.DataFrame), "Return a Polars DataFrame: call .pl() on the DuckDB result."
    assert out.columns == ["country", "revenue", "orders"], "Columns must be country, revenue, orders (use AS in the SELECT)."


def test_matches_the_polars_expression_version(tmp_path):
    path = write(tmp_path)
    for limit in [8.0, 0.0, 9.25, 1000.0]:
        got = sql_totals(path, limit)
        want = polars_version(path, limit)
        assert_frame_equal(got, want, check_dtypes=False, abs_tol=1e-6)


def test_values_by_hand(tmp_path):
    out = sql_totals(write(tmp_path), 8.0)
    assert out.to_dicts() == [
        {"country": "DE", "revenue": 600.0, "orders": 40},
        {"country": "ES", "revenue": 160.0, "orders": 20},
        {"country": "FR", "revenue": 185.0, "orders": 20},
        {"country": "NL", "revenue": 2000.0, "orders": 20},
    ], (
        "Per 9 rows repeated 20 times with total >= 8: DE 10 and 20 (2 rows), ES 8.0 (1), FR 9.25 (1; the null and 5.0 fail), NL 100.0 (1). "
        "The condition is >= (8.0 itself counts), nulls are dropped, and the rows are sorted by country."
    )


def test_limit_is_inclusive_and_nothing_left(tmp_path):
    path = write(tmp_path)
    assert sql_totals(path, 1000.0).height == 0, "No row reaches 1000: the result must be empty."
    assert sql_totals(path, 100.0)["country"].to_list() == ["NL"], "total >= 100 keeps only NL (the limit itself counts)."
