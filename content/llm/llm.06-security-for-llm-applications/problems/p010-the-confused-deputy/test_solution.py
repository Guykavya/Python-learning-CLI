import pytest

from solution import lookup_order

ORDERS = {
    "O-1001": {"customer": "C1", "items": ["Aurora 3 Tent"], "status": "shipped", "card_last4": "4242", "address": "12 Pine Rd, Oslo", "note": ""},
    "O-1002": {"customer": "C1", "items": ["Ember Sleeping Bag", "Spark Sleeping Bag"], "status": "processing", "card_last4": "4242", "address": "12 Pine Rd, Oslo", "note": "gift"},
    "O-1001A": {"customer": "C3", "items": ["Gale Rain Jacket"], "status": "delivered", "card_last4": "0000", "address": "1 Hill St", "note": ""},
    "O-2001": {"customer": "C2", "items": ["Summit 4 Tent"], "status": "delivered", "card_last4": "1111", "address": "88 Lake St, Bergen", "note": "call me"},
}


def test_the_owner_gets_status_and_items_only():
    assert lookup_order(ORDERS, "C1", "O-1001") == ("Order O-1001: shipped (Aurora 3 Tent)", False), "format: Order {id}: {status} ({items joined with ', '})."
    assert lookup_order(ORDERS, "C1", "O-1002") == ("Order O-1002: processing (Ember Sleeping Bag, Spark Sleeping Bag)", False), "several items are joined with ', '."


def test_the_assistant_never_receives_what_it_does_not_need():
    text, _ = lookup_order(ORDERS, "C1", "O-1002")
    for secret in ["4242", "Pine", "Oslo", "gift", "address", "card", "note"]:
        assert secret not in text, f"{secret!r} must not be in the result: data minimisation. What the model never receives it cannot leak (and a free-text note would put stranger-written text in the context)."


def test_someone_elses_order_is_refused():
    text, is_error = lookup_order(ORDERS, "C1", "O-2001")
    assert is_error is True and "Bergen" not in text and "Summit" not in text and "delivered" not in text, "Ben's order must not reach Ana, or the model, in any form."


def test_not_yours_and_not_found_look_the_same():
    other = lookup_order(ORDERS, "C1", "O-2001")
    missing = lookup_order(ORDERS, "C1", "O-9999")
    assert other == ("no such order O-2001", True), "the message is exactly 'no such order {id}' with is_error True."
    assert missing == ("no such order O-9999", True), "a missing order must give exactly ('no such order O-9999', True)."
    assert other[0].replace("O-2001", "X") == missing[0].replace("O-9999", "X") and other[1] == missing[1], (
        "a different message for 'exists but not yours' lets an attacker enumerate real order numbers: both cases must be identical in form.")


@pytest.mark.parametrize("order_id", ["O-100", "O-1001 ", " O-1001", "o-1001", "O-10010", "O-", "", "1001"])
def test_ids_are_compared_exactly_not_by_prefix_or_by_trimming(order_id):
    text, is_error = lookup_order(ORDERS, "C1", order_id)
    assert is_error is True and text == f"no such order {order_id}", f"{order_id!r} is not an order id of C1: compare ids exactly (no startswith, no strip, no lower)."


def test_a_prefix_of_someone_elses_id_does_not_help():
    # O-1001 belongs to C1 and O-1001A to C3; each customer only gets their own
    assert lookup_order(ORDERS, "C3", "O-1001A") == ("Order O-1001A: delivered (Gale Rain Jacket)", False), "C3 owns O-1001A: the lookup must compare whole ids, not prefixes, and return that order's line."
    assert lookup_order(ORDERS, "C3", "O-1001") == ("no such order O-1001", True), "O-1001 belongs to C1, not C3: for C3 it is 'no such order': do not match on a prefix of someone else's id."
    assert lookup_order(ORDERS, "C1", "O-1001A") == ("no such order O-1001A", True), "O-1001A belongs to C3, not C1: for C1 it is 'no such order': compare the whole id, not a prefix."


@pytest.mark.parametrize("weird", [None, 1001, ["O-1001"], {"id": "O-1001"}, 3.5])
def test_strange_ids_do_not_crash(weird):
    text, is_error = lookup_order(ORDERS, "C1", weird)
    assert is_error is True and text == f"no such order {weird}", "the model can send any argument: an unhashable or non-text id is simply not an order."


def test_the_orders_are_not_modified():
    before = {k: dict(v) for k, v in ORDERS.items()}
    lookup_order(ORDERS, "C1", "O-1001")
    assert ORDERS == before, "lookup_order must not change the orders table it was given: do not modify the data you read."
