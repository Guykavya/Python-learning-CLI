from solution import project_info

FULL = """
[project]
name = "hello-uv"
version = "0.1.0"
description = "Add your description here"
readme = "README.md"
requires-python = ">=3.11"
dependencies = ["requests>=2.31,<3"]

[build-system]
requires = ["uv_build>=0.13.12,<0.14.0"]
build-backend = "uv_build"
"""

BARE = """
[project]
name = "tiny"
version = "0.1.0"
dependencies = []
"""


def test_returns_a_tuple_of_three():
    result = project_info(FULL)
    assert isinstance(result, tuple), "Return a tuple (name, version, requires_python), not a list or dict."
    assert len(result) == 3, "The tuple needs exactly three items: name, version, requires-python."


def test_full_file():
    assert project_info(FULL) == ("hello-uv", "0.1.0", ">=3.11"), (
        "Read name, version and requires-python from the [project] table, in that order."
    )


def test_name_is_not_taken_from_another_table():
    text = '[build-system]\nbuild-backend = "uv_build"\n\n[project]\nname = "real"\nversion = "2.0"\nrequires-python = ">=3.12"\n'
    assert project_info(text) == ("real", "2.0", ">=3.12"), (
        "The [project] table may come after other tables. Go through data['project'], not the first table."
    )


def test_missing_requires_python_is_none():
    assert project_info(BARE) == ("tiny", "0.1.0", None), (
        "A missing key must give None. Use project.get('requires-python'), not project['requires-python']."
    )


def test_dash_key_name():
    text = '[project]\nname = "a"\nversion = "1"\nrequires-python = "~=3.11"\n'
    assert project_info(text)[2] == "~=3.11", "The key is spelled requires-python, with a dash, not an underscore."


def test_values_are_strings():
    name, version, requires = project_info(FULL)
    assert isinstance(version, str), "version is a string such as '0.1.0', do not convert it to a number."
