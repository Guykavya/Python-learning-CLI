import pytest

from solution import Nothing, Some


def half(n):
    return Some(n // 2) if n % 2 == 0 else Nothing()


def parse_int(text):
    return Some(int(text)) if text.isdigit() else Nothing()


def test_equality():
    assert Some(1) == Some(1), "Two Some objects holding equal values must be equal: write __eq__."
    assert Some(1) != Some(2), "Some(1) and Some(2) hold different values."
    assert Nothing() == Nothing(), "Any two Nothing objects are equal."


def test_some_never_equals_nothing_or_a_plain_value():
    assert Some(1) != Nothing(), "Some and Nothing are different variants (check the class in __eq__)."
    assert Nothing() != Some(1), "Nothing() == Some(1) must be False and must not crash."
    assert Some(1) != 1, "Some(1) is a wrapper, not the number 1."
    assert Nothing() != None, "Nothing() is an object, not Python's None."  # noqa: E711


def test_is_some():
    assert Some(3).is_some() is True, "Some(...).is_some() is True."
    assert Nothing().is_some() is False, "Nothing().is_some() is False."
    assert Some(None).is_some() is True, "Some(None) holds the value None: it is still a Some."


def test_unwrap_or():
    assert Some(5).unwrap_or(0) == 5, "Some keeps its own value, the default is ignored."
    assert Nothing().unwrap_or(0) == 0, "Nothing returns the default."
    assert Nothing().unwrap_or(None) is None


def test_unwrap():
    assert Some("x").unwrap() == "x", "unwrap on a Some returns the value."
    with pytest.raises(ValueError, match="called unwrap on Nothing"):
        Nothing().unwrap()


def test_map():
    assert Some(3).map(lambda n: n + 1) == Some(4), "map applies f to the value and wraps the result in Some."
    assert Nothing().map(lambda n: n + 1) == Nothing(), "map on Nothing gives Nothing (and does not call f)."


def test_map_does_not_call_f_on_nothing():
    calls = []
    Nothing().map(lambda n: calls.append(n))
    Nothing().and_then(lambda n: calls.append(n))
    assert calls == [], "There is no value, so f must not be called by map or and_then on Nothing."


def test_map_wraps_even_none():
    assert Some(3).map(lambda n: None) == Some(None), "map always wraps: f returning None gives Some(None), not Nothing."


def test_and_then_flattens():
    assert Some(8).and_then(half) == Some(4), "and_then returns f(value) as it is (f already returns an option)."
    assert Some(7).and_then(half) == Nothing(), "half(7) is Nothing, so the result is Nothing."
    assert Nothing().and_then(half) == Nothing(), "and_then on Nothing gives Nothing."


def test_chain_all_steps_succeed():
    result = Some(8).and_then(half).and_then(half).and_then(half)
    assert result == Some(1), "8 -> 4 -> 2 -> 1: every step returns Some."


def test_chain_stops_at_first_nothing():
    result = Some(6).and_then(half).and_then(half).map(lambda n: n * 100)
    assert result == Nothing(), "6 -> 3 -> half(3) is Nothing, and the rest of the chain is skipped."


def test_map_then_and_then_pipeline():
    got = Some("42").and_then(parse_int).map(lambda n: n * 2).unwrap_or(-1)
    assert got == 84, "'42' -> 42 -> 84."
    got = Some("4x").and_then(parse_int).map(lambda n: n * 2).unwrap_or(-1)
    assert got == -1, "'4x' does not parse: Nothing, so unwrap_or gives the default."


def test_nesting_is_preserved_by_map():
    assert Some(1).map(Some) == Some(Some(1)), "map does not flatten; that is what and_then is for."
