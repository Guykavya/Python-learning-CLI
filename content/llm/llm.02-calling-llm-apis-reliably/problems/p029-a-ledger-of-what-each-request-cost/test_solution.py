import pytest

from solution import Ledger

PRICES = {"fake-small": (1.0, 5.0), "fake-large": (15.0, 75.0)}         # illustrative placeholders
D1, D2 = "2025-03-01", "2025-03-02"


def test_one_clean_request():
    L = Ledger(PRICES)
    row = L.record("r1", "ann", D1, "fake-small", [(415, 45)])
    assert row == {"request_id": "r1", "user": "ann", "day": D1, "model": "fake-small", "attempts": 1,
                   "input_tokens": 415, "output_tokens": 45, "cost": pytest.approx((415 * 1.0 + 45 * 5.0) / 1e6)}, f"got {row}"
    assert L.rows == [row], "The ledger must keep the row it returns in L.rows."


def test_two_repairs_cost_three_calls():
    L = Ledger(PRICES)
    calls = [(415, 45), (507, 47), (601, 45)]
    row = L.record("r2", "bob", D1, "fake-small", calls)
    assert row["attempts"] == 3 and row["input_tokens"] == 1523 and row["output_tokens"] == 137, "add up EVERY billed call, the failed repairs too."
    assert row["cost"] == pytest.approx((1523 * 1.0 + 137 * 5.0) / 1e6), "Cost is (input x input price + output x output price) / 1e6 over the summed tokens of every call."
    assert row["cost"] > 3 * L.record("r3", "bob", D1, "fake-small", [(415, 45)])["cost"], "each repair re-sends a longer conversation, so three calls cost more than three clean ones."


def test_by_user_and_totals():
    L = Ledger(PRICES)
    L.record("a", "ann", D1, "fake-small", [(1000, 100)])
    L.record("b", "bob", D1, "fake-large", [(1000, 100)])
    L.record("c", "ann", D1, "fake-small", [(1000, 100), (1200, 100)])
    L.record("d", "ann", D2, "fake-large", [(1000, 100)])
    by = L.by_user(D1)
    assert list(by) == ["bob", "ann"], "most expensive user first: bob used the large model."
    assert by["ann"] == pytest.approx((1000 + 100 * 5 + 2200 + 200 * 5) / 1e6) and by["bob"] == pytest.approx((15000 + 7500) / 1e6), "by_user must add up the cost of all that user requests on that day, using each request model prices."
    assert L.total(D1) == pytest.approx(by["ann"] + by["bob"]), "total(day) must be the sum of the per-user costs for that day."
    assert L.total() == pytest.approx(L.total(D1) + L.total(D2)) and L.by_user("2025-01-01") == {}, "total() without a day must add all days, and by_user on a day with no rows must give an empty dict."


def test_refused_requests_cost_nothing_and_bad_input_is_rejected():
    L = Ledger(PRICES)
    assert L.record("x", "ann", D1, "fake-small", [])["cost"] == 0.0, "a request refused before any call (budget, validation) costs nothing."
    with pytest.raises(ValueError):
        L.record("x", "ann", D1, "fake-small", [(1, 1)])
    with pytest.raises(ValueError, match="fake-huge"):
        L.record("y", "ann", D1, "fake-huge", [(1, 1)])
    assert len(L.rows) == 1, "a rejected record must not be stored."
