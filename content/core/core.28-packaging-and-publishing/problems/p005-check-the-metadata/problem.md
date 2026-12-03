# Check the metadata

Before an upload you can check the `[project]` table of `pyproject.toml` yourself (chapter section 3.4). Write
`check_metadata(text)`, which takes the **text** of a `pyproject.toml` and returns a **sorted list of problem
messages** (an empty list when everything is fine).

**Rules**

- Read the text with `tomllib.loads`. If the text is not valid TOML, **do not catch** the error: let
  `tomllib.TOMLDecodeError` reach the caller.
- These six keys of the `[project]` table are required: `name`, `version`, `description`, `readme`,
  `requires-python`, `license`. Each missing key gives the message `missing <key>`, for example
  `missing requires-python`. A key that is present counts, even with an empty value.
- If there is **no `[project]` table at all**, all six keys are missing (six messages), and nothing else is reported.
- If `version` is present, it must be a **text** that follows the version grammar below. Otherwise the message is
  `bad version <repr>`, where `<repr>` is `repr(value)`, for example `bad version 'one.two'` or `bad version 1`
  (a number is not a version text).
- The result is sorted with `sorted()` (plain text order), and has no duplicates.
- Other keys (`authors`, `dependencies`, ...) are ignored.

**Version grammar** (the one of `parse_version`, problem p001, without epochs and local labels), applied to the text
as it is, in lower case: `[v]N(.N)*[[-_.]?(a|b|rc)[-_.]?N][.postN][.devN]`. It is this regular expression:

```python
VERSION = re.compile(r"v?\d+(?:\.\d+)*(?:[-_.]?(?:a|b|rc)[-_.]?\d+)?(?:\.post\d+)?(?:\.dev\d+)?")
```

Use `VERSION.fullmatch(value.lower())`. (Your own `parse_version` from p001 works too, if you catch its `ValueError`.)

**Example**

```python
text = '''
[project]
name = "greetkit"
version = "one.two"
'''
check_metadata(text)
# ["bad version 'one.two'", 'missing description', 'missing license', 'missing readme', 'missing requires-python']
```
