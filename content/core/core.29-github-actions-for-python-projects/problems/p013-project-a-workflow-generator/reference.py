import re


def _non_empty_list_of_str(spec, key, default=None):
    value = spec.get(key, default)
    if (not isinstance(value, list) or not value
            or any(not isinstance(item, str) for item in value)):
        raise ValueError(f"{key!r} must be a non-empty list of strings, got {value!r}")
    return value


def make_workflow(spec):
    python = _non_empty_list_of_str(spec, "python")
    systems = _non_empty_list_of_str(spec, "os", ["ubuntu-latest"])
    commands = _non_empty_list_of_str(spec, "commands", ["uv run pytest -q"])
    for command in commands:
        if re.search(r"\becho\b.*\$\{\{\s*secrets\.", command):
            raise ValueError(f"a command prints a secret: {command!r}")
    several = len(systems) > 1
    matrix = {"python": list(python)}
    if several:
        matrix = {"os": list(systems), "python": list(python)}
    steps = [
        {"uses": "actions/checkout@v5"},
        {"uses": "astral-sh/setup-uv@v6",
         "with": {"enable-cache": True, "python-version": "${{ matrix.python }}"}},
        {"run": "uv sync --locked"},
    ]
    steps += [{"run": command} for command in commands]
    return {
        "name": spec.get("name", "CI"),
        "on": {"push": {"branches": list(spec.get("branches", ["main"]))}, "pull_request": None},
        "permissions": {"contents": "read"},
        "jobs": {"test": {
            "name": "Python ${{ matrix.python }}" + (" on ${{ matrix.os }}" if several else ""),
            "runs-on": "${{ matrix.os }}" if several else systems[0],
            "strategy": {"fail-fast": False, "matrix": matrix},
            "steps": steps,
        }},
    }
