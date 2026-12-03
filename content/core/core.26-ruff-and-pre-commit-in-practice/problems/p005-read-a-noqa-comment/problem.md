# Read a noqa comment

A `# noqa` comment at the end of a line tells Ruff not to report violations on that line (chapter section 6).
Write `parse_noqa(line)`, which looks at **one line of source code** and returns:

- `None` when the line has no `noqa` directive,
- `"all"` for a **blanket** `# noqa` (nothing after it, or a colon with nothing usable),
- a **set of codes** such as `{"E501", "F401"}` for `# noqa: E501, F401`.

Rules, verified against real Ruff:

1. The comment starts at the first `#` that is **not inside a quoted string** (`'...'` or `"..."`; a backslash
   escapes the next character inside a string). A `#` inside a string is not a comment.
2. The comment must **start** with the word `noqa`: after the `#` there may be spaces, and the word is
   case-insensitive (`#noqa`, `# NOQA`, `#   noqa` are all fine). So `# explain; noqa: E501` is **not** a directive.
3. After `noqa`, an optional colon (spaces allowed on both sides: `# noqa : E501`, `# noqa:E501`) introduces
   the codes. A `noqa` with no colon at all is the blanket form: `"all"`.
4. Codes are separated by commas and/or spaces. A code is capital letters followed by digits
   (`[A-Z]+[0-9]+`). Reading stops at the first word that is not a code, so
   `# noqa: E501 because the URL is long` gives `{"E501"}`.
5. A **lower-case** code (`# noqa: e501`) is not a code, so nothing is read and the result is `None`.

**Example**

```python
parse_noqa("x = 1")                         # None
parse_noqa("x = 1  # noqa")                 # "all"
parse_noqa("x = 1  # noqa: E501, F401")     # {"E501", "F401"}
parse_noqa("x = '# noqa'")                  # None  (the # is inside a string)
```
