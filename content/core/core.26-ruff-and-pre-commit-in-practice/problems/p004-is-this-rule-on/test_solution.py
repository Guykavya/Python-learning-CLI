from solution import is_selected


def test_ignore_a_single_rule_of_a_family():
    assert is_selected("E501", ["E"], ["E501"]) is False, "select E, ignore E501: E501 is off because the ignore prefix (4) is longer than the select prefix (1)."
    assert is_selected("E711", ["E"], ["E501"]) is True, "select E, ignore E501: E711 does not match ignore, so it stays on."


def test_longer_select_beats_shorter_ignore():
    assert is_selected("E501", ["E501"], ["E"]) is True, "select E501, ignore E: the select prefix is longer, so E501 is on. Do not let any ignore match win."
    assert is_selected("E711", ["E501"], ["E"]) is False, "E711 matches only the ignore prefix E, so it is off."


def test_middle_lengths():
    assert is_selected("E501", ["E5"], ["E501"]) is False, "select E5 (2) against ignore E501 (4): ignore is longer, off."
    assert is_selected("E501", ["E50"], ["E5"]) is True, "select E50 (3) against ignore E5 (2): select is longer, on."


def test_tie_goes_to_ignore():
    assert is_selected("E501", ["E"], ["E"]) is False, "Same prefix in both lists: a tie. ignore wins, so the rule is off (use > not >=)."
    assert is_selected("F401", ["F401"], ["F401"]) is False, "A tie between equal full codes: off."


def test_nothing_selected_means_off():
    assert is_selected("E501", [], []) is False, "Nothing selects the rule: it is off (-1 is not greater than -1)."
    assert is_selected("E501", ["F"], []) is False, "select F does not match E501: off."


def test_no_ignore_list():
    assert is_selected("F401", ["F"], []) is True, "select F matches F401 and ignore is empty: on."


def test_several_prefixes_in_each_list():
    select = ["E", "F", "I"]
    ignore = ["E501", "F4", "I0"]
    assert is_selected("E711", select, ignore) is True, "E711 matches select E only: on."
    assert is_selected("E501", select, ignore) is False, "E501: ignore E501 (4) beats select E (1)."
    assert is_selected("F401", select, ignore) is False, "F401: ignore F4 (2) beats select F (1)."
    assert is_selected("F841", select, ignore) is True, "F841: F4 does not match, select F matches: on."
    assert is_selected("I001", select, ignore) is False, "I001: ignore I0 (2) beats select I (1)."
    assert is_selected("B006", select, ignore) is False, "B006 is not selected by anything: off."


def test_re_selecting_inside_an_ignored_family():
    assert is_selected("UP006", ["UP006"], ["UP"]) is True, "A longer select inside an ignored family turns one rule back on."
    assert is_selected("UP007", ["UP006"], ["UP"]) is False, "The other UP rules stay off."
