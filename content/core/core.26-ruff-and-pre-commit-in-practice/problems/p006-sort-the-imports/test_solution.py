import pytest

from solution import sort_imports

STD = {"os", "sys", "json", "re"}
THIRD = {"requests", "numpy", "Django", "attrs"}


def test_three_groups_in_order():
    lines = ["import sys", "from mylib import tool", "import requests", "import os", "from json import dumps"]
    want = ["import os", "import sys", "from json import dumps", "", "import requests", "", "from mylib import tool"]
    got = sort_imports(lines, STD, THIRD)
    assert got == want, f"Got {got}. Order: stdlib, then third party, then local, one '' between groups; import lines before from lines inside a group."


def test_plain_imports_come_before_from_imports_inside_a_group():
    got = sort_imports(["from json import dumps", "import sys", "from os import path", "import os"], STD, THIRD)
    assert got == ["import os", "import sys", "from json import dumps", "from os import path"], (
        f"Got {got}. Inside a group all 'import x' lines come first, then all 'from x import y' lines, each block by module name.")


def test_sorting_ignores_case():
    got = sort_imports(["import Django", "import attrs", "import numpy"], STD, THIRD)
    assert got == ["import attrs", "import Django", "import numpy"], f"Got {got}. Sort by module name in lower case: attrs < Django < numpy."


def test_dotted_module_belongs_to_its_top_level_group():
    got = sort_imports(["import requests", "import os.path", "import os"], STD, THIRD)
    assert got == ["import os", "import os.path", "", "import requests"], (
        f"Got {got}. os.path is stdlib because its top-level name is os; 'os' sorts before 'os.path'.")


def test_duplicates_removed_keeping_first():
    got = sort_imports(["import os", "import sys", "import os", "import sys"], STD, THIRD)
    assert got == ["import os", "import sys"], f"Got {got}. Exact duplicate lines are removed."


def test_same_module_keeps_input_order():
    got = sort_imports(["from os import path", "from os import getcwd", "from json import dumps"], STD, THIRD)
    assert got == ["from json import dumps", "from os import path", "from os import getcwd"], (
        f"Got {got}. Lines with the same module keep their input order: the sort must be stable and use only (kind, module) as the key.")


def test_empty_groups_add_no_blank_line():
    got = sort_imports(["import requests", "import numpy"], STD, THIRD)
    assert got == ["import numpy", "import requests"], f"Got {got}. Only one group: no '' at the start or the end."
    got = sort_imports(["import mine", "import sys"], STD, THIRD)
    assert got == ["import sys", "", "import mine"], f"Got {got}. stdlib and local only: exactly one '' between them."


def test_relative_imports_are_local_and_come_after_plain_imports():
    got = sort_imports(["from . import x", "import mine", "from .pkg import y"], STD, THIRD)
    assert got == ["import mine", "from . import x", "from .pkg import y"], (
        f"Got {got}. Relative imports have an empty top-level name: local group, after the plain imports. '.' sorts before '.pkg'.")


def test_blank_input_lines_are_ignored():
    got = sort_imports(["import sys", "", "   ", "import os"], STD, THIRD)
    assert got == ["import os", "import sys"], f"Got {got}. Blank input lines are skipped."


def test_empty_input():
    assert sort_imports([], STD, THIRD) == [], "No lines: return an empty list."


def test_other_lines_raise_value_error():
    with pytest.raises(ValueError):
        sort_imports(["import os", "x = 1"], STD, THIRD)
        pytest.fail("'x = 1' is not an import line: raise ValueError.")


def test_input_list_is_not_changed():
    lines = ["import sys", "import os", "import os"]
    copy = list(lines)
    sort_imports(lines, STD, THIRD)
    assert lines == copy, "Do not change the list you were given (no lines.sort(), no lines.remove())."
