## Hint 1

Which function turns a string of TOML into a dict? After you call it, which key holds the
`[project]` table, and which keys inside it do you want? Note that the key `requires-python` has a
dash, so it is a string key, not an attribute.

## Hint 2

```
data    = tomllib.loads(text)
project = data["project"]
return (project.get("name"), project.get("version"), project.get("requires-python"))
```

`dict.get(key)` returns `None` when the key is missing, which is exactly what the task asks for.
