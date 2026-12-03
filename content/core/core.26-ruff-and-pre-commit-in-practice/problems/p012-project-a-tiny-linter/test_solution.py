from solution import lint

SAMPLE = "\n".join([
    "import os, sys",
    "import json",
    "import re  # noqa: F401",
    "from math import pi, e",
    "",
    "",
    "def area(r):   ",
    "    if r == None:",
    "        return 0",
    "    return pi * r * r",
    "",
    "",
    "def describe(name):",
    '    print("This message is intentionally long so that it passes the limit of eighty-eight chars.")',
    '    print("This second message is also very long, but it is allowed to be: a log test needs it.")  # noqa: E501',
    "    return json.dumps(name)  # noqa",
]) + "\n"

RULES = ["E501", "W291", "E711", "F401"]


def test_chapter_sample_matches_real_ruff():
    got = lint(SAMPLE, RULES)
    want = [(1, 8, "F401"), (1, 12, "F401"), (4, 22, "F401"), (7, 13, "W291"), (8, 13, "E711"), (14, 89, "E501")]
    assert got == want, (
        f"Got {got}. Real Ruff gives {want}. Check: F401 columns are those of the NAMES (os, sys, e), 'pi' and 'json' are used, "
        "the noqa lines are hidden, and the result is sorted.")


def test_chapter_sample_without_noqa():
    got = lint(SAMPLE, RULES, use_noqa=False)
    want = [(1, 8, "F401"), (1, 12, "F401"), (3, 8, "F401"), (4, 22, "F401"), (7, 13, "W291"), (8, 13, "E711"),
            (14, 89, "E501"), (15, 89, "E501")]
    assert got == want, f"Got {got}. With use_noqa=False nothing is hidden: line 3 (re) and line 15 (E501) appear too. Real Ruff agrees."


def test_select_and_ignore_by_prefix():
    src = "if a == None:  \n    pass\n"
    assert lint(src, ["E", "W"]) == [(1, 9, "E711"), (1, 14, "W291")], "select E and W: both findings, sorted by column."
    assert lint(src, ["E", "W"], ignore=["E711"]) == [(1, 14, "W291")], "ignore E711 turns E711 off (longer prefix wins)."
    assert lint(src, ["E", "W"], ignore=["W"]) == [(1, 9, "E711")], "ignore W turns the whole W family off."
    assert lint(src, ["E7"], ignore=["E711"]) == [], "select E7 (2) against ignore E711 (4): the rule is off."
    assert lint(src, ["E711"], ignore=["E"]) == [(1, 9, "E711")], "select E711 (4) against ignore E (1): on. W291 is not selected."
    assert lint(src, []) == [], "Nothing selected: nothing reported."


def test_line_length_parameter():
    src = "x = 'abcdefghij'\n"
    assert lint(src, ["E501"]) == [], "16 characters is fine with the default limit 88."
    assert lint(src, ["E501"], line_length=10) == [(1, 11, "E501")], "Over the limit: E501 at column line_length + 1."
    assert lint(src, ["E501"], line_length=16) == [], "A line of exactly line_length characters is allowed (use >)."
    assert lint(src, ["E501"], line_length=15) == [(1, 16, "E501")], "16 > 15: E501 at column 16."


def test_noqa_variants():
    src = "\n".join([
        "if a == None:  # noqa",
        "if b == None:  # noqa: E501",
        "if c == None:  # noqa: E501, E711",
        "if d == None:  # explain; noqa: E711",
        'if e == None: s = "# noqa"',
    ]) + "\n"
    got = lint(src, ["E711"])
    assert got == [(2, 9, "E711"), (4, 9, "E711"), (5, 9, "E711")], (
        f"Got {got}. Line 1: blanket noqa hides it. Line 2: noqa lists only E501, so E711 stays. Line 3: E711 is listed, hidden. "
        "Line 4: the comment starts with 'explain', not a directive. Line 5: the # is inside a string, so no comment.")
    got = lint(src, ["E711"], use_noqa=False)
    assert got == [(n, 9, "E711") for n in range(1, 6)], f"Got {got}. With use_noqa=False all five lines are reported."


def test_noqa_hides_only_its_own_line_and_listed_code():
    long = "x = '" + "a" * 100 + "'"
    assert lint(long + "  # noqa: E501\n", ["E501"]) == [], "noqa: E501 hides the E501 of this line."
    assert lint(long + "  # noqa: W291\n", ["E501"]) == [(1, 89, "E501")], "noqa: W291 does not hide E501."
    got = lint(long + "\n" + long + "  # noqa\n", ["E501"])
    assert got == [(1, 89, "E501")], f"Got {got}. The noqa on line 2 must not hide the finding of line 1."


def test_unused_imports_and_their_columns():
    src = "import os\nimport sys, json\nfrom math import pi, sqrt\n\nprint(json.dumps(pi))\n"
    got = lint(src, ["F401"])
    assert got == [(1, 8, "F401"), (2, 8, "F401"), (3, 22, "F401")], (
        f"Got {got}. Unused: os (line 1, col 8), sys (line 2, col 8) and sqrt (line 3, col 22). json and pi are used.")
    assert lint("import os, sys\n", ["F401"]) == [(1, 8, "F401"), (1, 12, "F401")], "Two names on one line: two findings, at the column of each name."


def test_a_name_must_be_used_as_a_whole_word():
    src = "import os\nosx = 1\nprint(osx)\n"
    assert lint(src, ["F401"]) == [(1, 8, "F401")], "'os' appears only inside 'osx': it is not used. Use a whole-word search (\\b)."


def test_a_name_in_a_comment_is_not_a_use():
    src = "import os\n# os is great\nx = 1  # os again\n"
    assert lint(src, ["F401"]) == [(1, 8, "F401")], "Words in comments are not uses: cut the comments off before searching."


def test_import_forms_that_are_skipped():
    src = "import numpy as np\nfrom m import *\nfrom q import (a,\n    b)\n"
    got = lint(src, ["F401"])
    assert got == [], f"Got {got}. Lines with 'as', a star or parentheses are not handled (regex-lite): report nothing for them."


def test_imports_are_not_uses_of_themselves():
    src = "import os\nimport os.path\n"
    got = lint(src, ["F401"])
    assert got == [(1, 8, "F401"), (2, 8, "F401")], f"Got {got}. The text of import lines must not count as use of a name."


def test_several_findings_on_one_line_are_sorted():
    got = lint("import os, sys   \n", ["F", "W"])
    assert got == [(1, 8, "F401"), (1, 12, "F401"), (1, 15, "W291")], (
        f"Got {got}. Sort by line, then column. 'import os, sys' has 14 characters, so W291 starts at column 15.")


def test_whitespace_only_line_is_not_w291():
    assert lint("x = 1\n   \ny = 2\n", ["W"]) == [], "A line with only spaces has no visible character: not a W291 in this linter."


def test_clean_and_empty_sources():
    assert lint("", ["E", "W", "F"]) == [], "An empty file has no findings."
    assert lint("x = 1\nprint(x)\n", ["E", "W", "F"]) == [], "A clean file has no findings."


def test_not_equal_none_and_spacing():
    got = lint("if a != None: pass\nif b ==None: pass\nif c == None_value: pass\n", ["E711"])
    assert got == [(1, 9, "E711"), (2, 8, "E711")], (
        f"Got {got}. '!= None' counts, '==None' counts (column of None), but 'None_value' is not the word None.")
