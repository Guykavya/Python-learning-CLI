import pytest

from solution import read_deps


def call(text):
    """Call read_deps and turn a crash into a readable failure."""
    try:
        return read_deps(text)
    except KeyError as exc:
        pytest.fail(f"KeyError {exc}: a key you assumed is missing. Which section or key does this Cargo.toml not have?")
    except (TypeError, AttributeError) as exc:
        pytest.fail(f"{type(exc).__name__}: {exc}. Look at what type the value of a dependency really has.")


SHORT = """
[package]
name = "demo"
version = "0.1.0"

[dependencies]
rand = "0.9"
regex = "1.11.1"
"""

TABLE = """
[package]
name = "demo"
version = "0.1.0"

[dependencies]
serde = { version = "1.0", features = ["derive"] }
rand = "0.9"
"""

NO_VERSION = """
[dependencies]
local = { path = "../local" }
fancy = { git = "https://example.com/fancy.git" }
serde = { version = "1", default-features = false }
"""

DEV = """
[package]
name = "demo"

[dependencies]
rand = "0.9"

[dev-dependencies]
proptest = "1"
tempfile = { version = "3.10", features = [] }
"""

ONLY_DEV = """
[package]
name = "lib"

[dev-dependencies]
criterion = "0.5"
"""

NONE = """
[package]
name = "empty"
version = "0.1.0"
edition = "2024"
"""


def test_short_form():
    assert call(SHORT) == {"rand": "0.9", "regex": "1.11.1"}, "Short form: the value itself is the version string."


def test_table_form_gives_the_version_string():
    got = call(TABLE)
    assert got == {"serde": "1.0", "rand": "0.9"}, (
        f"Got {got!r}. serde = {{ version = ... }} is a table: return the string inside 'version', not the table.")


def test_table_without_version_is_star():
    got = call(NO_VERSION)
    assert got == {"local": "*", "fancy": "*", "serde": "1"}, (
        f"Got {got!r}. A table without 'version' (path or git) means any version: '*'.")


def test_dev_dependencies_are_included():
    got = call(DEV)
    assert got == {"rand": "0.9", "proptest": "1", "tempfile": "3.10"}, (
        f"Got {got!r}. [dev-dependencies] belong in the result too, and may use both forms.")


def test_only_dev_dependencies():
    assert call(ONLY_DEV) == {"criterion": "0.5"}, "There is no [dependencies] table here; [dev-dependencies] still count."


def test_no_dependency_sections_gives_empty_dict():
    assert call(NONE) == {}, "No dependency sections at all: return an empty dict."


def test_empty_dependencies_table():
    assert call("[dependencies]\n") == {}, "An empty [dependencies] table gives {}."


def test_result_is_a_fresh_plain_dict_of_strings():
    got = call(DEV)
    assert isinstance(got, dict), "Return a dict."
    assert all(isinstance(v, str) for v in got.values()), "Every value must be a version string."
