import tomllib

import pytest

from solution import check_metadata

GOOD = """
[project]
name = "greetkit"
version = "0.1.0"
description = "Tiny greeting helpers."
readme = "README.md"
requires-python = ">=3.11"
license = "MIT"
authors = [{ name = "Practice User" }]
dependencies = []
"""


def test_a_complete_project_has_no_problems():
    got = check_metadata(GOOD)
    assert got == [], f"Got {got}. All six keys are present and 0.1.0 is a valid version."


def test_chapter_example():
    text = '[project]\nname = "greetkit"\nversion = "one.two"\n'
    got = check_metadata(text)
    want = ["bad version 'one.two'", "missing description", "missing license", "missing readme", "missing requires-python"]
    assert got == want, f"Got {got}. Expected {want}: one message per missing key, plus the bad version, sorted."


@pytest.mark.parametrize("key", ["name", "version", "description", "readme", "requires-python", "license"])
def test_each_missing_key_is_reported(key):
    lines = [line for line in GOOD.splitlines() if not line.startswith(key + " ")]
    got = check_metadata("\n".join(lines))
    assert got == [f"missing {key}"], f"Got {got}. Removing only '{key}' must give exactly ['missing {key}'] (and no 'bad version')."


def test_no_project_table_means_everything_is_missing():
    got = check_metadata('[tool.ruff]\nline-length = 88\n')
    want = ["missing description", "missing license", "missing name", "missing readme", "missing requires-python", "missing version"]
    assert got == want, f"Got {got}. Without a [project] table all six keys are missing; use .get('project', {{}}). The list is sorted."
    assert check_metadata("") == want, "An empty text is valid TOML with no [project] table: the same six messages."


def test_bad_versions():
    for bad in ["one.two", "1.0..1", "1.0.banana", "", "1.", "2!1.0", "1.0+local"]:
        got = check_metadata(GOOD.replace('"0.1.0"', repr(bad).replace("'", '"')))
        assert got == [f"bad version {bad!r}"], f"Got {got} for version {bad!r}. Expected ['bad version {bad!r}'] (use {{value!r}} in the message)."


def test_good_spellings_pass():
    for ok in ["1", "1.2.3", "1.0rc1", "1.0-rc.1", "v1.2", "1.0.post1", "1.0.dev3", "1.0.0.0", "1.0RC1", "01.002"]:
        got = check_metadata(GOOD.replace('"0.1.0"', f'"{ok}"'))
        assert got == [], f"Got {got} for version {ok!r}, which follows the grammar (lower-case it before matching)."


def test_version_must_be_text():
    got = check_metadata(GOOD.replace('version = "0.1.0"', "version = 1"))
    assert got == ["bad version 1"], f"Got {got}. A TOML number is not a version text: report 'bad version 1' (check isinstance before .lower())."
    got = check_metadata(GOOD.replace('version = "0.1.0"', "version = 1.5"))
    assert got == ["bad version 1.5"], f"Got {got}. A float is not a version text either."


def test_missing_version_is_not_also_a_bad_version():
    text = GOOD.replace('version = "0.1.0"\n', "")
    got = check_metadata(text)
    assert got == ["missing version"], f"Got {got}. A missing version is only 'missing version'."


def test_empty_values_count_as_present():
    got = check_metadata(GOOD.replace('description = "Tiny greeting helpers."', 'description = ""'))
    assert got == [], f"Got {got}. The rule is about the key: an empty description is present."


def test_result_is_a_sorted_list():
    got = check_metadata('[project]\nversion = "x"\n')
    assert isinstance(got, list) and got == sorted(got), f"Got {got}. Return sorted(problems), a list."
    assert got[0] == "bad version 'x'", f"Got {got}. In sorted text order 'bad version ...' comes before 'missing ...'."


def test_invalid_toml_is_not_caught():
    with pytest.raises(tomllib.TOMLDecodeError):
        check_metadata("[project\nname = ")
    with pytest.raises(tomllib.TOMLDecodeError):
        check_metadata('[project]\nname = "a"\nname = "b"\n')
