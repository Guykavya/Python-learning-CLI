## Approach

Parse the text into dicts with `tomllib.loads`, take the `[project]` table and read three keys.
`.get` gives `None` for a missing key without raising `KeyError`.

## Code

```python
import tomllib


def project_info(text):
    project = tomllib.loads(text)["project"]
    return (
        project.get("name"),
        project.get("version"),
        project.get("requires-python"),
    )
```

## Complexity

O(n) in the length of the text (parsing). Reading three keys is O(1).

## Another way

Open the real file instead of a string: `with open("pyproject.toml", "rb") as f: data = tomllib.load(f)`.
The rest is identical. The string version is better for tests because it needs no file on disk.
