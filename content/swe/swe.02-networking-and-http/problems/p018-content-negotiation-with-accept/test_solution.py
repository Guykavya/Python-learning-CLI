import pytest

from solution import choose

JSON_HTML = ["application/json", "text/html"]


def test_examples():
    assert choose("text/html, application/json;q=0.5", JSON_HTML) == "text/html", "The highest q wins; no q means q=1, so text/html beats application/json;q=0.5."
    assert choose("*/*", JSON_HTML) == "application/json", "A tie: the server's order decides."
    assert choose("text/*;q=0.8, text/html;q=0", ["text/html", "text/plain"]) == "text/plain", "A q=0 on text/html means it is refused: the other text type must be chosen."
    assert choose("image/png", ["application/json"]) is None, "When nothing offered matches the Accept header, return None."


def test_q_values_decide():
    assert choose("application/json;q=0.3, text/html;q=0.9", JSON_HTML) == "text/html", "The type with the higher q value must win."
    assert choose("application/json;q=0.9, text/html;q=0.3", JSON_HTML) == "application/json", "The type with the higher q value must win, whatever its position in the header."


def test_default_q_is_one():
    assert choose("text/html, application/json;q=0.99", JSON_HTML) == "text/html", "A missing q is 1, which is higher than 0.99."


def test_most_specific_range_wins_even_with_a_lower_q():
    assert choose("*/*;q=1.0, application/json;q=0.1, text/html;q=0.2", JSON_HTML) == "text/html", (
        "Exact ranges give the q of an offered type, even when '*/*' has a higher q.")
    assert choose("text/*;q=0.9, text/html;q=0.1, text/plain;q=0.2", ["text/html", "text/plain"]) == "text/plain", "The most specific range wins: text/html;q=0.1 beats text/* for text/html, so text/plain is chosen."


def test_q_zero_means_not_acceptable():
    assert choose("*/*, application/json;q=0", JSON_HTML) == "text/html", "q=0 removes that type, even with */* around."
    assert choose("application/json;q=0", ["application/json"]) is None, "q=0 means 'not acceptable': return None if that is the only match."
    assert choose("text/*;q=0", ["text/html"]) is None, "A wildcard with q=0 also excludes the types it matches."


def test_wildcards():
    assert choose("text/*", ["application/json", "text/csv"]) == "text/csv", "text/* must match the text types offered, and not the application ones."
    assert choose("application/*;q=0.2, text/*;q=0.4", ["application/json", "text/csv"]) == "text/csv", "Compare the q values of the ranges: text/* (0.4) beats application/* (0.2)."


def test_parameters_and_case_are_ignored():
    assert choose("TEXT/HTML; charset=utf-8; q=0.8, Application/JSON;level=1", JSON_HTML) == "application/json", "Type names are case-insensitive and parameters like charset must be ignored, only q counts."
    assert choose("text/html;q=0.5;charset=utf-8", ["text/html"]) == "text/html", "The q parameter must be found even when it comes after other parameters."


def test_no_or_empty_header_accepts_anything():
    assert choose(None, JSON_HTML) == "application/json", "A missing Accept header (None) means anything is fine: take the first offered type."
    assert choose("", JSON_HTML) == "application/json", "An empty Accept header means anything is fine: take the first offered type."
    assert choose("   ", JSON_HTML) == "application/json", "An Accept header with only spaces means anything is fine: take the first offered type."


def test_nothing_offered():
    assert choose("*/*", []) is None, "With nothing offered there is nothing to choose: return None."


def test_bad_q_and_junk_ranges():
    assert choose("text/html;q=abc, application/json;q=0.2", JSON_HTML) == "application/json", "A q that is not a number counts as 0."
    assert choose("garbage, text/html", JSON_HTML) == "text/html", "A range with no '/' is ignored."


def test_returns_the_offered_string_as_given():
    assert choose("text/html", ["Text/HTML"]) == "Text/HTML", "Return the offered type with its original spelling, not the lower-cased one."
