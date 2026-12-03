# Read the Ruff settings

Ruff reads its settings from `pyproject.toml` (chapter section 4). The line length lives in the `[tool.ruff]`
table, and the rule selection lives in the `[tool.ruff.lint]` table:

```toml
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F", "I"]
ignore = ["E501"]
```

Write `ruff_settings(text)`. It takes the **text** of a `pyproject.toml` file and returns a tuple
`(line_length, select, ignore)`.

- `line_length` is `[tool.ruff] line-length`, or `88` when it is missing.
- `select` is `[tool.ruff.lint] select`, or `[]` when it is missing.
- `ignore` is `[tool.ruff.lint] ignore`, or `[]` when it is missing.
- A file with no `[tool.ruff]` table at all (or no `[tool]` table) gives `(88, [], [])`.
- Use `tomllib.loads`. If the text is not valid TOML, let `tomllib.TOMLDecodeError` escape: do **not** catch it.

**Example**

```python
text = '''
[tool.ruff]
line-length = 100

[tool.ruff.lint]
select = ["E", "F"]
'''
ruff_settings(text)      # (100, ["E", "F"], [])
ruff_settings("")        # (88, [], [])
```
