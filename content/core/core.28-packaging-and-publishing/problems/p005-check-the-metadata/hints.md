## Hint 1

Start with what `tomllib.loads` gives you: a dict. If the `[project]` table is absent, what should the code look at
instead? Which loop builds one message per **missing** key, and where must the version check sit so it only runs when
the key exists? Also think about what a version of the wrong **type** does to a method such as `.lower()`.

## Hint 2

```
project = tomllib.loads(text).get("project", {})
problems = [f"missing {key}" for key in REQUIRED if key not in project]
if "version" in project:
    value = project["version"]
    if not (isinstance(value, str) and VERSION.fullmatch(value.lower())):
        problems.append(f"bad version {value!r}")
return sorted(problems)
```
