import re
from itertools import product

import pytest

from solution import make_workflow


# ---- helpers: the chapter's linter (section 6.5) and the matrix rule of problem p001 -------------------------------
def lint_workflow(wf):
    issues = []
    on = wf.get("on", wf.get(True))
    triggers = [on] if isinstance(on, str) else list(on or [])
    if "permissions" not in wf:
        issues.append("no top-level permissions (the token gets the default rights)")
    uses_checkout = False
    for job_name, job in wf.get("jobs", {}).items():
        for number, step in enumerate(job.get("steps", []), start=1):
            where = f"job {job_name!r} step {number}"
            action = step.get("uses")
            if action and not action.startswith("./"):
                name, _, ref = action.partition("@")
                if ref in ("main", "master", ""):
                    issues.append(f"{where}: {action} is not pinned (uses a moving branch)")
                if name.startswith("actions/checkout"):
                    uses_checkout = True
            command = step.get("run", "")
            if re.search(r"\becho\b.*\$\{\{\s*secrets\.", command):
                issues.append(f"{where}: a secret is printed with echo")
    if "pull_request_target" in triggers and uses_checkout:
        issues.append("pull_request_target together with a checkout (runs untrusted code with secrets)")
    return sorted(issues)


def expand_matrix(matrix, include=(), exclude=()):
    axes = dict(matrix)
    combos = [dict(zip(axes, values)) for values in product(*axes.values())]
    combos = [c for c in combos
              if not any(all(c.get(k) == v for k, v in e.items()) for e in exclude)]
    for entry in include:
        matched = False
        for combo in combos:
            if all(combo[k] == v for k, v in entry.items() if k in axes):
                combo.update(entry)
                matched = True
        if not matched:
            combos.append(dict(entry))
    return combos


def job(wf):
    return wf["jobs"]["test"]


def steps(wf):
    return job(wf)["steps"]


LINUX, WIN, MAC = "ubuntu-latest", "windows-latest", "macos-latest"


# ---- tests ----------------------------------------------------------------------------------------------------------
def test_minimal_spec_uses_the_defaults():
    wf = make_workflow({"python": ["3.12"]})
    assert wf["name"] == "CI", f"Got name {wf.get('name')!r}. The default name is 'CI'."
    assert wf["on"] == {"push": {"branches": ["main"]}, "pull_request": None}, f"Got on={wf.get('on')!r}. Default: push on main, and pull_request without options (key 'on' is the text 'on')."
    assert job(wf)["runs-on"] == LINUX, f"Got runs-on={job(wf)['runs-on']!r}. One operating system (default ubuntu-latest) is written directly, not as a matrix expression."
    assert job(wf)["strategy"] == {"fail-fast": False, "matrix": {"python": ["3.12"]}}, f"Got strategy={job(wf)['strategy']!r}. With one os the matrix has only the python axis, and fail-fast is False."
    assert job(wf)["name"] == "Python ${{ matrix.python }}", f"Got job name {job(wf)['name']!r}. With one os the name has no 'on ...' part."
    assert [s.get("run") for s in steps(wf)[2:]] == ["uv sync --locked", "uv run pytest -q"], "After checkout and setup-uv: uv sync --locked, then the default command uv run pytest -q."


def test_result_passes_the_chapter_linter():
    specs = [{"python": ["3.12"]},
             {"python": ["3.11", "3.13"], "os": [LINUX, WIN], "commands": ["uv run ruff check", "uv run pytest -q"]},
             {"python": ["3.10"], "name": "Checks", "branches": ["main", "release/*"]}]
    for spec in specs:
        issues = lint_workflow(make_workflow(spec))
        assert issues == [], f"For {spec!r} the linter found {issues}. A generated workflow must pass the linter: top-level permissions, pinned actions, no secret echo."


def test_permissions_are_least_privilege_at_the_top():
    wf = make_workflow({"python": ["3.12"]})
    assert wf["permissions"] == {"contents": "read"}, f"Got {wf.get('permissions')!r}. Write permissions: {{contents: read}} at the TOP of the workflow."
    assert "permissions" not in job(wf), "Put the permissions at workflow level, not (only) inside the job."


def test_matrix_size_one_os():
    # Hand trace: 1 os x 2 python = 2 jobs.
    wf = make_workflow({"python": ["3.11", "3.13"]})
    combos = expand_matrix(job(wf)["strategy"]["matrix"])
    assert len(combos) == 2, f"Got {len(combos)} jobs, expected 2 (1 os x 2 versions)."
    assert [c["python"] for c in combos] == ["3.11", "3.13"], "The versions must stay in the order given."


def test_matrix_size_two_os():
    # Hand trace: 2 os x 2 python = 4 jobs, os first (os outer, python inner).
    wf = make_workflow({"python": ["3.11", "3.13"], "os": [LINUX, WIN]})
    matrix = job(wf)["strategy"]["matrix"]
    assert list(matrix) == ["os", "python"], f"Got matrix keys {list(matrix)}. With several operating systems the matrix has the axes os, then python."
    combos = expand_matrix(matrix)
    assert len(combos) == 4, f"Got {len(combos)} jobs, expected 4 (2 os x 2 versions)."
    assert combos[0] == {"os": LINUX, "python": "3.11"} and combos[-1] == {"os": WIN, "python": "3.13"}, f"Got {combos}. Product order: first os outermost."
    assert job(wf)["runs-on"] == "${{ matrix.os }}", f"Got runs-on={job(wf)['runs-on']!r}. With several operating systems the job runs on ${{{{ matrix.os }}}}."
    assert job(wf)["name"] == "Python ${{ matrix.python }} on ${{ matrix.os }}", f"Got job name {job(wf)['name']!r}. With several os the name ends with 'on ${{{{ matrix.os }}}}'."


def test_matrix_size_three_by_three():
    # Hand trace: 3 os x 3 python = 9 jobs.
    wf = make_workflow({"python": ["3.11", "3.12", "3.13"], "os": [LINUX, WIN, MAC]})
    assert len(expand_matrix(job(wf)["strategy"]["matrix"])) == 9, "3 operating systems x 3 versions must give 9 jobs."


def test_setup_uv_gets_the_matrix_python_and_the_cache():
    wf = make_workflow({"python": ["3.12"]})
    setup = [s for s in steps(wf) if s.get("uses", "").startswith("astral-sh/setup-uv@")]
    assert len(setup) == 1, f"Got {len(setup)} setup-uv steps, expected exactly 1."
    assert setup[0].get("with", {}).get("python-version") == "${{ matrix.python }}", f"Got with={setup[0].get('with')!r}. The step must pass python-version: ${{{{ matrix.python }}}} (exactly that text)."
    assert setup[0]["with"].get("enable-cache") is True, "Turn the cache on: enable-cache: True."


def test_step_order_and_commands():
    wf = make_workflow({"python": ["3.12"], "commands": ["uv run ruff check", "uv run ruff format --check", "uv run pytest -q"]})
    got = steps(wf)
    assert got[0] == {"uses": "actions/checkout@v5"}, f"Got first step {got[0]!r}. The checkout comes first: without it the runner has no code."
    assert got[1]["uses"].startswith("astral-sh/setup-uv@"), "The second step is setup-uv."
    assert got[2] == {"run": "uv sync --locked"}, f"Got third step {got[2]!r}. Then uv sync --locked."
    assert [s["run"] for s in got[3:]] == ["uv run ruff check", "uv run ruff format --check", "uv run pytest -q"], "The given commands follow, one step each, in the given order."
    assert len(got) == 6, f"Got {len(got)} steps, expected 6 (3 fixed + 3 commands)."


def test_actions_are_pinned_to_tags_never_branches():
    wf = make_workflow({"python": ["3.12"], "os": [LINUX, WIN]})
    uses = [s["uses"] for s in steps(wf) if "uses" in s]
    assert uses, "The workflow has no 'uses' steps at all."
    for action in uses:
        name, _, ref = action.partition("@")
        assert ref not in ("", "main", "master"), f"{action!r} is not pinned. Use a tag such as @v5, never a branch or nothing."
        assert re.fullmatch(r"v\d+(\.\d+)*|[0-9a-f]{40}", ref), f"{action!r}: the reference {ref!r} should be a version tag like v5 (or a 40-character commit id)."


def test_versions_stay_strings():
    wf = make_workflow({"python": ["3.9", "3.10", "3.11"]})
    versions = job(wf)["strategy"]["matrix"]["python"]
    assert versions == ["3.9", "3.10", "3.11"], f"Got {versions!r}. Versions are text: '3.10' must stay '3.10' (the number 3.10 is 3.1)."
    assert all(isinstance(v, str) for v in versions), "Every version in the matrix must be a str."


def test_options_name_branches_commands():
    wf = make_workflow({"python": ["3.12"], "name": "Checks", "branches": ["main", "release/*"], "commands": ["uv run pytest"]})
    assert wf["name"] == "Checks", f"Got name {wf['name']!r}."
    assert wf["on"]["push"]["branches"] == ["main", "release/*"], f"Got branches {wf['on']['push']['branches']!r}."
    assert wf["on"]["pull_request"] is None, "pull_request is listed without options (None)."


def test_the_spec_is_not_changed_and_lists_are_copied():
    spec = {"python": ["3.11", "3.13"], "os": [LINUX, WIN], "commands": ["uv run pytest -q"], "branches": ["main"]}
    snapshot = {k: list(v) for k, v in spec.items()}
    wf = make_workflow(spec)
    assert spec == snapshot, "make_workflow changed the spec it was given."
    job(wf)["strategy"]["matrix"]["python"].append("3.99")
    job(wf)["strategy"]["matrix"]["os"].append("x")
    wf["on"]["push"]["branches"].append("dev")
    assert spec == snapshot, "The result shares its lists with the spec: copy them (list(...)), so changing the result cannot change the spec."


@pytest.mark.parametrize("spec", [
    {"python": []},
    {},
    {"python": None},
    {"python": "3.12"},
    {"python": ("3.12",)},
    {"python": [3.10]},
    {"python": ["3.11", 3.12]},
    {"python": [3]},
    {"python": [None]},
    {"python": ["3.12"], "os": []},
    {"python": ["3.12"], "os": "ubuntu-latest"},
    {"python": ["3.12"], "os": [None]},
    {"python": ["3.12"], "commands": []},
    {"python": ["3.12"], "commands": "uv run pytest"},
])
def test_refuses_a_bad_spec(spec):
    with pytest.raises(ValueError):
        make_workflow(spec)


@pytest.mark.parametrize("command", ["echo ${{ secrets.TOKEN }}", "echo token=${{secrets.TOKEN}} > out.txt"])
def test_refuses_a_command_that_prints_a_secret(command):
    with pytest.raises(ValueError):
        make_workflow({"python": ["3.12"], "commands": ["uv run pytest -q", command]})


def test_a_secret_used_without_echo_is_not_refused_by_the_generator():
    wf = make_workflow({"python": ["3.12"], "commands": ["echo hello", "uv run pytest -q"]})
    assert len(steps(wf)) == 5, "Only a command that echoes a secret is refused; 'echo hello' is a normal command."
