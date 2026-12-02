import pytest

from solution import parse_verdict

CASES = [
    ("PASS", True), ("fail", False), ("Verdict: pass", True), ("VERDICT: FAIL - the number differs", False),
    ('{"verdict": "correct", "reason": "same facts"}', True), ('{"verdict": "incorrect", "reason": "wrong number"}', False),
    ('Sure! {"verdict": "fail"} Anything else?', False), ('{"verdict": "PASS"}', True),
    ("The answer is incorrect.", False), ("I think it might pass or fail", None),
    ("", None), ("The answer looks fine to me.", None),
]


@pytest.mark.parametrize("text,expected", CASES)
def test_twelve_replies(text, expected):
    assert parse_verdict(text) is expected, f"{text!r} -> {expected}"


def test_whole_words_only():
    assert parse_verdict("It is incorrect") is False, "'incorrect' must not be read as the word 'correct'."
    assert parse_verdict("passing grade") is None and parse_verdict("failure") is None, "'passing' and 'failure' are not the words pass and fail."


def test_unreadable_json_and_unknown_verdicts():
    assert parse_verdict('{"verdict": "maybe"}') is None, "An unknown verdict word such as 'maybe' must give None (abstain), not True or False."
    assert parse_verdict('{"verdict": 1}') is None, "the verdict must be a string."
    assert parse_verdict('{"result": "pass"}') is True, "no 'verdict' key: fall back to reading the words."
    assert parse_verdict('{"verdict": "pass"') is True, "a broken JSON object falls back to reading the words."
    assert parse_verdict('{"verdict": "pass", "reason": "no failure found"}') is True, "JSON wins over the words in the reason."
