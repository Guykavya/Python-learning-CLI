# Build: `requirements.txt` to `pyproject.toml`

This is what `uv init` plus `uv add -r requirements.txt` does for you, written as code. Copy
`starter.py` to `solution.py` and write

```python
requirements_to_pyproject(text, name, version)   # -> (toml_text, warnings)
```

`text` is the content of a `requirements.txt`. `name` and `version` are plain strings. The function
returns a tuple:

1. `toml_text`: the text of a `pyproject.toml` that **parses with `tomllib`** and has
   - `[project]` with `name`, `version`, `requires-python = ">=3.11"` and `dependencies`;
   - `dependencies` is the list of requirement specs, in the **same order** as in the file;
2. `warnings`: a list of strings about lines that were **skipped**.

Rules for the lines of `text` (numbered from 1):

- **Blank lines** and lines whose first non-space character is `#` are ignored (no warning).
- An **inline comment** is removed: the part from a `#` that has whitespace before it, to the end of the
  line. Then strip the line. (`requests>=2.31,<3   # HTTP client` becomes `requests>=2.31,<3`.)
- A line that starts with `-` is an **option**, such as `-r other.txt` or `--index-url URL`. It is not a
  dependency. Skip it and add a warning in exactly this form, with the stripped line text:
  `line 4: skipped '-r other.txt'`
- Every other line is one spec. Keep it **exactly** as written (after the comment and the strip):
  `==` and `>=` pins, extras (`pytest[cov]>=8`), and environment markers
  (`numpy ; python_version >= "3.11"`) all stay.
- The specs go into the TOML as **strings**, so a `"` or a `\` inside a spec must be escaped
  (`\"` and `\\`). Names and versions you may write as they are.
- No dependencies: write `dependencies = []`.

**Example**

```python
text = "# runtime\nrequests>=2.31,<3  # HTTP\n\n-r dev.txt\nsix==1.17.0\n"
toml_text, warnings = requirements_to_pyproject(text, "demo", "0.1.0")
warnings    # ["line 4: skipped '-r dev.txt'"]
```

and `toml_text` could look like

```text
[project]
name = "demo"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = [
    "requests>=2.31,<3",
    "six==1.17.0",
]
```

(The exact layout of spaces and newlines does not matter; the tests parse the text back with `tomllib`.)
