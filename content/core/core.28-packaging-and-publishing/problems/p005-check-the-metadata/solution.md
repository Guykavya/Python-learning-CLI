## Approach

Load the TOML, take the `[project]` table (or an empty dict), and collect one message per missing required key. Add the
version message when the key exists but the value is not a text that matches the grammar. Sort at the end.

## Code

```python
import re
import tomllib

REQUIRED = ["name", "version", "description", "readme", "requires-python", "license"]
VERSION = re.compile(r"v?\d+(?:\.\d+)*(?:[-_.]?(?:a|b|rc)[-_.]?\d+)?(?:\.post\d+)?(?:\.dev\d+)?")


def check_metadata(text):
    project = tomllib.loads(text).get("project", {})
    problems = [f"missing {key}" for key in REQUIRED if key not in project]
    if "version" in project:
        value = project["version"]
        if not (isinstance(value, str) and VERSION.fullmatch(value.lower())):
            problems.append(f"bad version {value!r}")
    return sorted(problems)
```

## Complexity

O(size of the file) to parse; O(k log k) to sort the k messages.

## Another way

A real project may list `version` in `dynamic = ["version"]` (a plugin computes it). A fuller checker would treat a
key that is listed in `dynamic` as present. You could also validate the `readme` path exists, or that `license` is a
valid SPDX text; both need the file system or a data table, so this problem leaves them out.
