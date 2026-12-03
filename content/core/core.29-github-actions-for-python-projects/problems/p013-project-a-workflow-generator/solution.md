## Approach

The generator is a **validator followed by a template**. Validation is done first and in one place, so that no half-built
workflow can leave the function. The template has a fixed part (permissions, checkout, setup-uv, install) that carries the
policy, and a variable part (matrix, runner, commands) that comes from the spec. Because the policy is in the template,
every generated workflow passes the linter of section 6.5 by construction, and the tests prove it by running the linter on
the result.

## Code

```python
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
```

## Complexity

O(size of the spec).

## Another way

Write the template as a YAML text with placeholders and fill it with a template engine; or build the pieces with small
functions (`checkout_step()`, `setup_uv_step(cache)`) so that a reusable workflow or a composite action can share them.
The next step in real life is to run the **real** `actionlint` on the YAML that `yaml.safe_dump` makes from your dict,
as the chapter does in section 9.1.
