## Approach

The three bugs are independent:

1. **A missing name is hidden.** `.get(..., {})` and `.get(..., "")` return a default, so `${{ matrix.pythn }}` becomes an
   empty text, exactly the silent failure the chapter warns about. Index the dict directly (or test with `in`) and raise
   `KeyError`.
2. **Spaces.** The pattern has literal spaces, so only the form with exactly one space on each side matches; `${{matrix.os}}`
   is left in the text unchanged (no error, which makes the bug hard to see). `\s*` on both sides accepts any number of
   spaces, including none.
3. **Depth.** `partition(".")` splits at the first dot only, so the rest of the path is used as one key. Split at every
   dot and walk the dict level by level.

## Code

```python
import re


def lookup(path, context):
    value = context
    for part in path.split("."):
        if not isinstance(value, dict) or part not in value:
            raise KeyError(f"unknown context value: {path}")
        value = value[part]
    return value


def expand_expression(text, context):
    def replace(match):
        return str(lookup(match.group(1), context))
    return re.sub(r"\$\{\{\s*(\S+?)\s*\}\}", replace, text)
```

## Complexity

O(length of the text + total length of the paths).

## Another way

`str.format_map` with a custom mapping can do dotted lookups too, but the `${{ }}` syntax is not the one `format` uses,
so a regular expression with a replacement function is the natural tool. In real GitHub, an unknown name is replaced by
an empty text, and `actionlint` is the tool that reports it before the run.
