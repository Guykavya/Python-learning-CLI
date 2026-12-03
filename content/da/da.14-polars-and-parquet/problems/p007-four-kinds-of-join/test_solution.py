import polars as pl

from solution import join_counts


def orders():
    return pl.DataFrame({"order_id": [1, 2, 3, 4, 5, 6], "user_id": [1, 1, 2, 3, 9, None]})


def test_unique_users():
    users = pl.DataFrame({"user_id": [1, 2, 4, 5], "name": ["a", "b", "c", "d"]})
    got = join_counts(orders(), users)
    assert got == {"inner": 3, "left": 6, "anti": 3, "semi": 3}, (
        "Matched orders are 1, 1, 2 (3 rows). Unmatched are user 3, user 9 and the NULL id (3 rows): "
        "a null key never matches. left keeps all 6 orders; anti keeps the 3 unmatched; semi keeps the 3 matched."
    )


def test_duplicate_users_repeat_rows_in_inner_and_left_only():
    users = pl.DataFrame({"user_id": [1, 1, 2], "name": ["a", "a2", "b"]})
    got = join_counts(orders(), users)
    assert got["inner"] == 5, "Orders 1 and 2 match two user rows each (4) plus order 3 once: inner has 5 rows."
    assert got["left"] == 8, "left = the 5 matched rows plus the 3 unmatched orders (3, 9, null) once each = 8."
    assert got["semi"] == 3 and got["anti"] == 3, (
        "semi and anti never repeat a left row, however many matches there are: both stay at 3."
    )


def test_no_overlap():
    users = pl.DataFrame({"user_id": [100], "name": ["z"]})
    got = join_counts(orders(), users)
    assert got == {"inner": 0, "left": 6, "anti": 6, "semi": 0}, "With no common ids nothing is matched: inner 0, semi 0, anti and left 6."


def test_plain_ints_and_input_unchanged():
    o, u = orders(), pl.DataFrame({"user_id": [1], "name": ["a"]})
    got = join_counts(o, u)
    assert all(type(v) is int for v in got.values()), "Counts must be plain ints (use .height)."
    assert o.columns == ["order_id", "user_id"] and u.columns == ["user_id", "name"], "Joins must not change the inputs."
