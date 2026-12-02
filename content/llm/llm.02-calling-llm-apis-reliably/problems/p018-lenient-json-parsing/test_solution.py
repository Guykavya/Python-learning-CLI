import json

import pytest

from solution import ParseError, parse_json_lenient

FENCE = "`" * 3
GOOD = {"vendor": "Acme Ltd", "invoice_number": "INV-001", "total": 10.0}


def test_plain_object():
    assert parse_json_lenient(json.dumps(GOOD)) == GOOD, "A plain JSON object must be parsed to the same dict."


def test_fence_and_chatter_around_the_object():
    text = "Sure! Here is the JSON:\n" + FENCE + "json\n" + json.dumps(GOOD) + "\n" + FENCE + "\nLet me know if you need more."
    assert parse_json_lenient(text) == GOOD, "strip the code fence and ignore the sentences around the object."


def test_braces_and_quotes_inside_strings():
    obj = {"note": "use } and { carefully", "quote": 'he said "hi}"', "n": 1}
    assert parse_json_lenient("Result: " + json.dumps(obj) + " done") == obj, "a brace inside a JSON string (even after an escaped quote) is not structure."


def test_nested_objects_and_the_first_of_two():
    nested = {"a": {"b": {"c": 1}}, "d": [1, {"e": 2}]}
    assert parse_json_lenient(json.dumps(nested) + " and also " + json.dumps({"x": 9})) == nested, "return the FIRST complete object, nested braces included."


def test_no_object():
    with pytest.raises(ParseError):
        parse_json_lenient("I could not find an invoice in this document.")


def test_cut_off_object_is_reported_as_not_closed():
    with pytest.raises(ParseError, match="not closed"):
        parse_json_lenient(json.dumps(GOOD)[:30])


def test_invalid_json_is_reported():
    with pytest.raises(ParseError, match="^invalid JSON"):
        parse_json_lenient('{"total": 10.0,}')
    assert issubclass(ParseError, ValueError), "ParseError must be a subclass of ValueError."
