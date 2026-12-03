import polars as pl

from solution import revenue_by_country


def frame():
    return pl.DataFrame(
        {
            "country": ["FR", "DE", "ES", "DE", "US", "FR", "ES", "ES"],
            "total": [30.0, 10.0, 5.0, 20.0, None, None, None, 5.0],
        }
    )


def test_columns():
    out = revenue_by_country(frame())
    assert out.columns == ["country", "revenue"], "Return exactly the columns country and revenue (use .alias('revenue'))."


def test_values_sorted_with_tiebreak():
    out = revenue_by_country(frame())
    assert out.to_dicts() == [
        {"country": "DE", "revenue": 30.0},
        {"country": "FR", "revenue": 30.0},
        {"country": "ES", "revenue": 10.0},
        {"country": "US", "revenue": 0.0},
    ], (
        "Expected DE 30, FR 30 (tie: DE before FR), ES 10 (5 + null + 5), US 0.0 (all null). "
        "Sort by revenue descending then country ascending: descending=[True, False]."
    )


def test_order_is_stable_across_input_order():
    df = frame()
    shuffled = df.reverse()
    assert revenue_by_country(df).to_dicts() == revenue_by_country(shuffled).to_dicts(), (
        "The result depends on the row order of the input: group_by has no stable group order, so sort explicitly."
    )


def test_single_group():
    df = pl.DataFrame({"country": ["DE", "DE"], "total": [1.5, 2.5]})
    assert revenue_by_country(df).to_dicts() == [{"country": "DE", "revenue": 4.0}], "One country: one row with the sum 4.0."


def test_input_not_mutated():
    df = frame()
    revenue_by_country(df)
    assert df.columns == ["country", "total"] and df.height == 8, "The input changed: group_by returns a new frame."
