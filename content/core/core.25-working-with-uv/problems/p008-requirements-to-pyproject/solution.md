## Approach

First pass: classify each line (ignore, option with a warning, or spec). Second pass: write TOML text,
escaping the two characters that are special inside a TOML basic string, backslash and double quote
(backslash first, otherwise you would escape your own escapes).

## Code

```python
def find_inline_comment(line):
    for index, ch in enumerate(line):
        if ch == "#" and index > 0 and line[index - 1] in " \t":
            return index
    return -1


def toml_string(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def requirements_to_pyproject(text, name, version):
    specs = []
    warnings = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if line == "" or line.startswith("#"):
            continue
        cut = find_inline_comment(line)
        if cut != -1:
            line = line[:cut].strip()
        if line.startswith("-"):
            warnings.append("line " + str(number) + ": skipped '" + line + "'")
            continue
        specs.append(line)

    lines = [
        "[project]",
        "name = " + toml_string(name),
        "version = " + toml_string(version),
        'requires-python = ">=3.11"',
    ]
    if specs:
        lines.append("dependencies = [")
        for spec in specs:
            lines.append("    " + toml_string(spec) + ",")
        lines.append("]")
    else:
        lines.append("dependencies = []")
    return "\n".join(lines) + "\n", warnings
```

## Complexity

O(n) in the number of characters of the text (each line is scanned a constant number of times).

## Another way

Let a library write the TOML: `tomli_w.dumps({...})` handles all the escaping (it is a small package, not in the
standard library, which can only read TOML). Or reuse uv itself: `uv init --bare` followed by
`uv add -r requirements.txt` does the whole conversion, and also locks and installs. Writing the text yourself
shows what the tool changes in the file.
