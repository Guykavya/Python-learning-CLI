import tomllib

import pytest

from solution import ruff_settings


def call(text):
    try:
        return ruff_settings(text)
    except KeyError as exc:
        pytest.fail(f"KeyError {exc}: a table or key is missing in this file. Use .get(key, {{}}) when walking down the tables.")


FULL = """
[project]
name = "demo"

[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I"]
ignore = ["E501"]
"""

ONLY_LINE = """
[tool.ruff]
line-length = 79
"""

ONLY_LINT = """
[tool.ruff.lint]
select = ["B"]
"""

OTHER_TOOL = """
[tool.pytest.ini_options]
addopts = "-q"
"""


def test_full_file():
    assert call(FULL) == (100, ["E", "F", "I"], ["E501"]), "All three settings are present: return them as written."


def test_only_line_length():
    assert call(ONLY_LINE) == (79, [], []), "No [tool.ruff.lint] table: select and ignore default to empty lists."


def test_only_lint_table():
    assert call(ONLY_LINT) == (88, ["B"], []), "No line-length: default 88. Missing ignore: []."


def test_empty_text():
    assert call("") == (88, [], []), "An empty file has no settings: (88, [], [])."


def test_no_ruff_table_but_other_tools():
    assert call(OTHER_TOOL) == (88, [], []), "[tool] exists but has no 'ruff' key: use the defaults."


def test_no_tool_table_at_all():
    assert call('[project]\nname = "x"\n') == (88, [], []), "There is no [tool] table: use the defaults."


def test_lint_table_without_select():
    text = '[tool.ruff.lint]\nignore = ["F401"]\n'
    assert call(text) == (88, [], ["F401"]), "A lint table with only ignore: select is [] and ignore is kept."


def test_returns_a_tuple_of_three():
    got = call(FULL)
    assert isinstance(got, tuple) and len(got) == 3, "Return a tuple (line_length, select, ignore)."


def test_invalid_toml_raises():
    with pytest.raises(tomllib.TOMLDecodeError):
        ruff_settings("[tool.ruff\nline-length = ")

