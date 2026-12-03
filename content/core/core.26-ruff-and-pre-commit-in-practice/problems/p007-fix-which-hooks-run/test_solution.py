from solution import hooks_to_run

HOOKS = [
    {"id": "trailing-whitespace"},
    {"id": "ruff-check", "types": ["python"]},
    {"id": "check-yaml", "types": ["yaml"]},
    {"id": "tests-only", "files": r"^tests/"},
    {"id": "no-migrations", "exclude": r"^migrations/"},
    {"id": "docs-markdown", "types": ["markdown"], "files": r"^docs/"},
]


def test_hooks_without_filters_run_on_any_file():
    got = hooks_to_run([{"id": "a"}, {"id": "b"}], ["whatever.txt"])
    assert got == ["a", "b"], f"Got {got}. A hook with no filters accepts every file and runs, in config order."


def test_no_changed_files_runs_nothing():
    got = hooks_to_run(HOOKS, [])
    assert got == [], f"Got {got}. With no changed files no hook runs, even one without filters."


def test_files_is_a_regular_expression_searched_in_the_path():
    got = hooks_to_run([{"id": "t", "files": r"^tests/"}], ["tests/test_a.py"])
    assert got == ["t"], f"Got {got}. 'files' is a regular expression: use re.search, not ==."
    got = hooks_to_run([{"id": "t", "files": r"test_"}], ["tests/test_a.py"])
    assert got == ["t"], f"Got {got}. 'files' is searched anywhere in the path (re.search), so 'test_' matches 'tests/test_a.py'."
    got = hooks_to_run([{"id": "t", "files": r"^tests/"}], ["src/app.py"])
    assert got == [], f"Got {got}. src/app.py does not match ^tests/, so the hook is skipped."


def test_exclude_skips_matching_files():
    hooks = [{"id": "no-migrations", "exclude": r"^migrations/"}]
    got = hooks_to_run(hooks, ["migrations/0001.py"])
    assert got == [], f"Got {got}. The only changed file matches 'exclude', so the hook must be skipped."
    got = hooks_to_run(hooks, ["migrations/0001.py", "app.py"])
    assert got == ["no-migrations"], f"Got {got}. app.py is not excluded, so the hook runs."


def test_types_filter():
    hooks = [{"id": "ruff", "types": ["python"]}]
    got = hooks_to_run(hooks, ["README.md", "data.yaml"])
    assert got == [], f"Got {got}. No python file changed: 'types' must be checked (.py is python, .md is markdown, .yaml is yaml)."
    got = hooks_to_run(hooks, ["a.py", "README.md"])
    assert got == ["ruff"], f"Got {got}. a.py is python, so the hook runs."


def test_types_with_several_values_and_the_text_type():
    hooks = [{"id": "fmt", "types": ["yaml", "markdown"]}, {"id": "any-text", "types": ["text"]}]
    assert hooks_to_run(hooks, ["ci.yml"]) == ["fmt"], "A .yml file is of type yaml; the hook accepts yaml or markdown."
    assert hooks_to_run(hooks, ["Makefile"]) == ["any-text"], "A file with another extension has type 'text'."
    assert hooks_to_run(hooks, ["a.py"]) == [], "A .py file is python: neither hook accepts it."


def test_all_filters_must_pass_on_the_same_file():
    hooks = [{"id": "docs-md", "files": r"^docs/", "types": ["markdown"]}]
    got = hooks_to_run(hooks, ["docs/a.py", "src/b.md"])
    assert got == [], f"Got {got}. docs/a.py fails 'types', src/b.md fails 'files': no single file passes both, so the hook is skipped."
    got = hooks_to_run(hooks, ["docs/a.py", "docs/guide.md"])
    assert got == ["docs-md"], f"Got {got}. docs/guide.md passes both filters."


def test_realistic_commit_in_config_order():
    got = hooks_to_run(HOOKS, ["app.py", "README.md"])
    assert got == ["trailing-whitespace", "ruff-check", "no-migrations"], (
        f"Got {got}. Expected the housekeeping hook, ruff (app.py is python) and no-migrations (nothing excluded); "
        "not check-yaml, tests-only or docs-markdown. Keep the config order.")
    got = hooks_to_run(HOOKS, ["tests/test_a.py", "docs/guide.md", "ci.yml", "migrations/0001.py"])
    assert got == ["trailing-whitespace", "ruff-check", "check-yaml", "tests-only", "no-migrations", "docs-markdown"], (
        f"Got {got}. Every hook has at least one accepting file here (no-migrations accepts the other three files).")
