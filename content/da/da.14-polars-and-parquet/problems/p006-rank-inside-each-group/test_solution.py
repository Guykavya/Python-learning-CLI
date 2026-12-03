import polars as pl

from solution import rank_in_group


def frame():
    return pl.DataFrame(
        {
            "country": ["DE", "FR", "DE", "FR", "DE", "DE", "ES", "ES"],
            "user": ["a", "e", "b", "f", "c", "d", "g", "h"],
            "total": [50.0, 5.0, 70.0, 9.0, 70.0, 10.0, None, 4.0],
        }
    )


def test_rank_values():
    out = rank_in_group(frame())
    assert out["rank"].to_list() == [3, 2, 1, 1, 1, 4, None, 1], (
        "Expected DE: b and c tie for 1, a is 3, d is 4; FR: f is 1, e is 2; ES: h is 1 and the null total g has a null rank. "
        "Use rank(method='min', descending=True).over('country')."
    )


def test_rows_columns_and_order_kept():
    out = rank_in_group(frame())
    assert out.columns == ["country", "user", "total", "rank"], "Keep the original columns and add rank last."
    assert out["user"].to_list() == list("aebfcdgh"), "The rows must stay in the input order: do not sort or group the frame."


def test_ties_use_min_not_average():
    df = pl.DataFrame({"country": ["X"] * 4, "user": list("abcd"), "total": [3.0, 3.0, 3.0, 1.0]})
    out = rank_in_group(df)
    assert out["rank"].to_list() == [1, 1, 1, 4], (
        "Three rows tie for first (all 1) and the next is 4. method='average' gives 2.0, 'dense' gives 2, 'ordinal' 1,2,3."
    )


def test_groups_are_independent():
    df = pl.DataFrame({"country": ["A", "B", "A", "B"], "user": list("wxyz"), "total": [1.0, 100.0, 2.0, 200.0]})
    assert rank_in_group(df)["rank"].to_list() == [2, 2, 1, 1], "Rank inside each country, not over the whole column."


def test_input_not_mutated():
    df = frame()
    rank_in_group(df)
    assert df.columns == ["country", "user", "total"], "The input gained a column: return the new frame instead."
