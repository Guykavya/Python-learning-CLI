import datetime as dt

import polars as pl
import pytest

from solution import build_dataset, summary

CSV = """sale_id,shop,unit_price,units,day
501, North ,$4.50,10,2026-04-02
502,south,"1,250.00",1,2026-04-15
503,NORTH,n/a,3,2026-04-20
504,East,2.00,two,2026-05-01
502,south,"1,200.00",1,2026-04-15
505,,7,5,07/05/2026
506,West,$3.25,4,31/12/2025
507,East,9.5,2,sometime
,North,1,1,2026-05-03
508,north,6,1,2026-05-09
504,East,2.00,6,2026-05-01
509,EAST ,0.5,20,2026-06-30
"""


def row(sale_id, shop, price, units, day, total, month):
    return {"sale_id": sale_id, "shop": shop, "unit_price": price, "units": units, "day": day, "total": total, "month": month}


EXPECTED = [
    row(501, "north", 4.5, 10, dt.date(2026, 4, 2), 45.0, "2026-04"),
    row(502, "south", 1200.0, 1, dt.date(2026, 4, 15), 1200.0, "2026-04"),
    row(503, "north", None, 3, dt.date(2026, 4, 20), None, "2026-04"),
    row(504, "east", 2.0, 6, dt.date(2026, 5, 1), 12.0, "2026-05"),
    row(505, None, 7.0, 5, dt.date(2026, 5, 7), 35.0, "2026-05"),
    row(506, "west", 3.25, 4, dt.date(2025, 12, 31), 13.0, "2025-12"),
    row(507, "east", 9.5, 2, None, 19.0, "unknown"),
    row(508, "north", 6.0, 1, dt.date(2026, 5, 9), 6.0, "2026-05"),
    row(509, "east", 0.5, 20, dt.date(2026, 6, 30), 10.0, "2026-06"),
]


@pytest.fixture
def built(tmp_path):
    out = tmp_path / "ds"
    cleaned = build_dataset(CSV, out)
    return cleaned, out


def test_returns_a_dataframe_with_the_right_columns(built):
    cleaned, _ = built
    assert isinstance(cleaned, pl.DataFrame), "build_dataset must return the cleaned DataFrame (collect the lazy query)."
    assert cleaned.columns == ["sale_id", "shop", "unit_price", "units", "day", "total", "month"], (
        "Columns must be sale_id, shop, unit_price, units, day, total, month (total and month added last)."
    )


def test_schema_is_typed(built):
    cleaned, _ = built
    assert cleaned.schema == {
        "sale_id": pl.Int64, "shop": pl.String, "unit_price": pl.Float64,
        "units": pl.Int64, "day": pl.Date, "total": pl.Float64, "month": pl.String,
    }, "Types must be Int64, String, Float64, Int64, Date, Float64, String. Cast after cleaning the text (strict=False)."


def test_row_count_and_ids(built):
    cleaned, _ = built
    assert cleaned["sale_id"].to_list() == [501, 502, 503, 504, 505, 506, 507, 508, 509], (
        "12 raw rows: the row without a sale_id is dropped and the earlier copies of 502 and 504 are replaced. "
        "9 rows, sorted by sale_id."
    )


def test_cleaned_values_row_by_row(built):
    cleaned, _ = built
    got = cleaned.to_dicts()
    for want in EXPECTED:
        have = [r for r in got if r["sale_id"] == want["sale_id"]]
        assert have == [want], (
            "Row %d is wrong. Expected %r but got %r. Check: shop strip+lower and empty -> null; price without $ and comma "
            "(n/a -> null); units text -> null; both date formats (07/05/2026 is 7 May); duplicates keep the LAST row." % (want["sale_id"], want, have)
        )


def test_duplicates_keep_the_last_row(built):
    cleaned, _ = built
    by_id = {r["sale_id"]: r for r in cleaned.to_dicts()}
    assert by_id[502]["unit_price"] == 1200.0, "Sale 502 appears twice: the later row (1,200.00) is the correction."
    assert by_id[504]["units"] == 6, "Sale 504 appears twice: the later row (units 6) wins, not the one with 'two'."


def test_partition_folders(built):
    _, out = built
    names = sorted(p.name for p in out.iterdir())
    assert names == ["month=2025-12", "month=2026-04", "month=2026-05", "month=2026-06", "month=unknown"], (
        "One folder per month, including month=unknown for the sale with the bad date. Use write_parquet(out_dir, partition_by='month')."
    )


def test_dataset_reads_back_typed(built):
    cleaned, out = built
    lazy = pl.scan_parquet(out)
    assert lazy.collect_schema()["day"] == pl.Date and lazy.collect_schema()["total"] == pl.Float64, (
        "The dataset on disk must keep the types (Date, Float64), not text."
    )
    assert lazy.collect().height == 9, "The dataset must hold the 9 cleaned rows."


def test_summary(built):
    _, out = built
    got = summary(out)
    assert got.columns == ["month", "shop", "revenue", "orders"], "summary columns: month, shop, revenue, orders."
    assert got.to_dicts() == [
        {"month": "2025-12", "shop": "west", "revenue": 13.0, "orders": 1},
        {"month": "2026-04", "shop": "north", "revenue": 45.0, "orders": 2},
        {"month": "2026-04", "shop": "south", "revenue": 1200.0, "orders": 1},
        {"month": "2026-05", "shop": None, "revenue": 35.0, "orders": 1},
        {"month": "2026-05", "shop": "east", "revenue": 12.0, "orders": 1},
        {"month": "2026-05", "shop": "north", "revenue": 6.0, "orders": 1},
        {"month": "2026-06", "shop": "east", "revenue": 10.0, "orders": 1},
    ], (
        "Expected 7 rows. 2026-04 north: orders 2 but revenue 45.0 (the null total is skipped by sum). "
        "month 'unknown' is left out; a null shop sorts first inside its month."
    )


def test_a_second_small_file(tmp_path):
    text = 'sale_id,shop,unit_price,units,day\n1, a ,"$1,000.50",2,01/02/2026\n1,b,5,1,2026-02-03\n2,,3,1,garbage\n'
    out = tmp_path / "d2"
    cleaned = build_dataset(text, out)
    assert cleaned["sale_id"].to_list() == [1, 2], "Two distinct ids remain: id 1 appears twice and the last row wins."
    assert cleaned["shop"].to_list() == ["b", None], "Row 1 is now the second one (shop b); row 2 has an empty shop -> null."
    assert cleaned["month"].to_list() == ["2026-02", "unknown"], "Row 2 has an unreadable date: month 'unknown'."
    assert summary(out).to_dicts() == [{"month": "2026-02", "shop": "b", "revenue": 5.0, "orders": 1}], (
        "Only the dated row counts in the summary."
    )
    text2 = 'sale_id,shop,unit_price,units,day\n7,x,"$1,000.50",2,01/02/2026\n'
    c2 = build_dataset(text2, tmp_path / "d3")
    assert c2["unit_price"].to_list() == [1000.5] and c2["day"].to_list() == [dt.date(2026, 2, 1)], (
        "'$1,000.50' becomes 1000.5 and 01/02/2026 is 1 February (day/month/year)."
    )
