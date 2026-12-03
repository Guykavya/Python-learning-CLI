import tomllib

import pytest

from solution import parse_scripts, resolve

PYPROJECT = """
[project]
name = "greetkit"
version = "0.1.0"

[project.scripts]
greet = "greetkit.cli:main"
shout = "tools.cli:run"

[project.gui-scripts]
window = "greetkit.gui:start"

[build-system]
requires = ["uv_build"]
"""


def test_parse_scripts_reads_the_table_in_order():
    got = parse_scripts(PYPROJECT)
    assert got == {"greet": "greetkit.cli:main", "shout": "tools.cli:run"}, f"Got {got}. Read only [project.scripts]; gui-scripts is another table."
    assert list(got) == ["greet", "shout"], f"Got order {list(got)}. Keep the order of the file."
    assert type(got) is dict, "Return a plain dict."


def test_parse_scripts_without_the_tables_gives_empty_dict():
    no_scripts = '[project]\nname = "x"\nversion = "1"\n'
    assert parse_scripts(no_scripts) == {}, "A [project] table without scripts must give {} (use .get('scripts', {}))."
    assert parse_scripts('[tool.ruff]\nline-length = 88\n') == {}, "No [project] table: also {} (not a KeyError)."
    assert parse_scripts("") == {}, "An empty file is valid TOML: {}."


def test_parse_scripts_does_not_hide_toml_errors():
    with pytest.raises(tomllib.TOMLDecodeError):
        parse_scripts("[project.scripts\ngreet = ")


@pytest.mark.parametrize("spec,want", [
    ("greetkit.cli:main", ("greetkit.cli", "main")),
    ("tools.cli:run", ("tools.cli", "run")),
    ("pkg:func", ("pkg", "func")),
    ("a.b.c.d:_private", ("a.b.c.d", "_private")),
    ("json:dumps", ("json", "dumps")),
    ("Pkg2.Mod_3:Main", ("Pkg2.Mod_3", "Main")),
])
def test_resolve_valid(spec, want):
    got = resolve(spec)
    assert got == want, f"resolve({spec!r}) gave {got!r}, expected {want!r}: a tuple (module, attribute)."


@pytest.mark.parametrize("spec", [
    "greetkit.cli", "greetkit.cli:", ":main", "greetkit..cli:main", "greet kit:main", "", ":", "a:b:c",
    "pkg.mod:obj.attr", "pkg.mod:main [extra]", ".pkg:main", "pkg.:main", "1pkg:main", "pkg:1main", "pkg-name:main",
    "pkg:main ", " pkg:main"])
def test_resolve_invalid(spec):
    with pytest.raises(ValueError) as info:
        resolve(spec)
    assert repr(spec) in str(info.value), f"The message for {spec!r} must contain the specification (use {{spec!r}} in the f-string)."
