## Approach

Three layers, each small. `comment_start` and `parse_noqa` (from problem 5) read comments and `noqa` directives. `is_selected` (from problem 4) decides whether a code is on. `find_violations` produces
every raw finding of the file; `F401` is the only rule that needs the whole file, so imports are
collected first and judged after all lines were read. `lint` joins the layers.

## Code

```python
import re

NOQA = re.compile(r"^#\s*noqa(?:\s*:\s*(?P<codes>.*))?$", re.IGNORECASE)
CODE = re.compile(r"[A-Z]+[0-9]+$")


def comment_start(line):
    quote = None
    i = 0
    while i < len(line):
        ch = line[i]
        if quote:
            if ch == "\\":
                i += 1
            elif ch == quote:
                quote = None
        elif ch in "'\"":
            quote = ch
        elif ch == "#":
            return i
        i += 1
    return -1


def parse_noqa(line):
    start = comment_start(line)
    if start < 0:
        return None
    match = NOQA.match(line[start:])
    if not match:
        return None
    if match.group("codes") is None:
        return "all"
    codes = set()
    for word in re.split(r"[,\s]+", match.group("codes").strip()):
        if not CODE.match(word):
            break
        codes.add(word)
    return codes or None


def is_selected(code, select, ignore):
    best_select = max((len(p) for p in select if code.startswith(p)), default=-1)
    best_ignore = max((len(p) for p in ignore if code.startswith(p)), default=-1)
    return best_select > best_ignore


def find_violations(lines, line_length):
    found = []
    imports = []
    for number, line in enumerate(lines, start=1):
        if len(line) > line_length:
            found.append((number, line_length + 1, "E501"))
        stripped = line.rstrip()
        if stripped and stripped != line:
            found.append((number, len(stripped) + 1, "W291"))
        match = re.search(r"(==|!=)\s*None\b", line)
        if match:
            found.append((number, line.index("None", match.start()) + 1, "E711"))
        names = re.match(r"\s*(import\s+|from\s+\S+\s+import\s+)(.+?)\s*(#.*)?$", line)
        if names and "(" not in line and "*" not in line and " as " not in line:
            offset = names.start(2)
            for part in names.group(2).split(","):
                name = part.strip()
                imports.append((number, offset + part.index(name) + 1, name))
                offset += len(part) + 1
    code_text = "\n".join(
        line[: comment_start(line)] if comment_start(line) >= 0 else line
        for line in lines
        if not re.match(r"\s*(import|from)\s", line)
    )
    for number, column, name in imports:
        if not re.search(r"\b" + re.escape(name) + r"\b", code_text):
            found.append((number, column, "F401"))
    return found


def lint(source, select, ignore=(), line_length=88, use_noqa=True):
    lines = source.splitlines()
    result = []
    for number, column, code in find_violations(lines, line_length):
        if not is_selected(code, select, ignore):
            continue
        noqa = parse_noqa(lines[number - 1]) if use_noqa else None
        if noqa == "all" or (noqa and code in noqa):
            continue
        result.append((number, column, code))
    return sorted(result)
```

## Complexity

O(n * m) for `n` lines and `m` imported names (each unused-name check searches the code text once); everything else
is linear in the size of the file.

## Another way

A real linter does not use regular expressions on text. It **parses** the file into a syntax tree, so `"== None"`
inside a string or a comment is never a finding, and it tracks scopes, so a name is "used" only where it is really
visible. Ruff does this in Rust, for hundreds of rules, in one pass; the regex version is enough to show the
architecture: find findings, filter by settings, filter by `noqa`, sort.
