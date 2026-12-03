import polars as pl

from solution import build_query, run_query


def write(tmp_path):
    df = pl.DataFrame(
        {
            "order_id": list(range(1, 9)),
            "country": ["DE", "FR", "DE", "DE", "ES", "FR", "DE", "DE"],
            "month": ["2026-02", "2026-01", "2026-01", "2026-03", "2026-01", "2026-02", "2026-01", "2026-02"],
            "total": [10.0, 5.0, 20.0, 7.5, 1.0, 2.0, 3.5, None],
        }
    )
    path = tmp_path / "orders.parquet"
    df.write_parquet(path)
    return path, df


def eager(df, country):
    return (
        df.filter(pl.col("country") == country)
        .group_by("month")
        .agg(pl.col("total").sum().alias("revenue"))
        .sort("month")
    )


def test_build_query_is_lazy(tmp_path):
    path, _ = write(tmp_path)
    lf = build_query(path, "DE")
    assert isinstance(lf, pl.LazyFrame), (
        "build_query must return a LazyFrame. Start with pl.scan_parquet (not read_parquet) and do not call collect() inside it."
    )


def test_schema_known_without_running(tmp_path):
    path, _ = write(tmp_path)
    lf = build_query(path, "DE")
    assert lf.collect_schema().names() == ["month", "revenue"], "The plan must end with exactly the columns month and revenue."


def test_run_query_collects(tmp_path):
    path, _ = write(tmp_path)
    out = run_query(build_query(path, "DE"))
    assert isinstance(out, pl.DataFrame), "run_query must return a DataFrame: call .collect() on the LazyFrame."


def test_result_equals_eager_version(tmp_path):
    path, df = write(tmp_path)
    for country in ["DE", "FR", "ES"]:
        got = run_query(build_query(path, country))
        assert got.to_dicts() == eager(df, country).to_dicts(), "The lazy result differs from the eager one for %s." % country
    got = run_query(build_query(path, "DE"))
    assert got.to_dicts() == [
        {"month": "2026-01", "revenue": 23.5},
        {"month": "2026-02", "revenue": 10.0},
        {"month": "2026-03", "revenue": 7.5},
    ], "DE by month: Jan 20.0 + 3.5, Feb 10.0 + null, Mar 7.5, sorted by month (sum skips the null)."


def test_unknown_country_gives_empty_result(tmp_path):
    path, _ = write(tmp_path)
    assert run_query(build_query(path, "XX")).height == 0, "No row for that country: an empty frame, not an error."
