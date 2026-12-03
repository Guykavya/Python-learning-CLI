## Hint 1

Run the tests and read the **first** failure. Which input was it, and what did the function return or raise?
What type does `tomllib` give for `rand = "0.9"`, and what type for `serde = { version = ... }`? Which
sections does the function look at, and what happens when a section is missing from the dictionary?

## Hint 2

```
data = tomllib.loads(text)
deps = {}
for section in ("dependencies", "dev-dependencies"):
    for name, spec in data.get(section, {}).items():      # .get(...): a missing section is just {}
        if spec is a str:   deps[name] = spec
        else:               deps[name] = spec.get("version", "*")
return deps
```
