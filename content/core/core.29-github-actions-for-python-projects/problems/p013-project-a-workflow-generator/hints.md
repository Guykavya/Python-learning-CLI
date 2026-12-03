## Hint 1

Split the work in two: **check the spec first**, then **build the dict**. Which mistakes must stop the function before it
builds anything (see the list of refusals), and what type does a version have to be? For the building part: what changes
in the result when there is more than one operating system (the matrix, `runs-on`, the job name)? Which parts of the result
are the same for every spec (permissions, the three first steps)? Why should you copy the lists?

## Hint 2

```
python = spec.get("python")
if not isinstance(python, list) or not python or any(not isinstance(v, str) for v in python): raise ValueError(...)
oses = spec.get("os", ["ubuntu-latest"]);  commands = spec.get("commands", ["uv run pytest -q"])   # same checks: non-empty list of str
for command in commands: if re.search(r"\becho\b.*\$\{\{\s*secrets\.", command): raise ValueError(...)
several = len(oses) > 1
matrix = {"os": list(oses), "python": list(python)} if several else {"python": list(python)}
steps = [checkout@v5, setup-uv@v6 with {...}, {"run": "uv sync --locked"}] + [{"run": c} for c in commands]
return {"name": ..., "on": ..., "permissions": {"contents": "read"}, "jobs": {"test": {...}}}
```
