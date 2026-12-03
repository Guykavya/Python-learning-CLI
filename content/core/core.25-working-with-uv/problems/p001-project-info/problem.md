# Read pyproject.toml with tomllib

`uv init` writes a `pyproject.toml`. It is TOML text, and since Python 3.11 the standard library can
read it:

```python
import tomllib

data = tomllib.loads('[project]\nname = "demo"\n')   # text in, dicts out
data["project"]["name"]                               # 'demo'
```

`tomllib.loads(text)` takes a **string**. (`tomllib.load(file)` takes a file opened in **binary**
mode.) A TOML table such as `[project]` becomes a nested dict, so the project name is at
`data["project"]["name"]`.

Copy `starter.py` to `solution.py` and write `project_info(text)`. It receives the text of a
`pyproject.toml` and returns a tuple `(name, version, requires_python)`, all strings from the
`[project]` table.

If a key is missing (a real file may have no `requires-python`), return `None` in its place.

**Example**

```python
text = '''
[project]
name = "hello-uv"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []
'''
project_info(text)    # ('hello-uv', '0.1.0', '>=3.11')
```
