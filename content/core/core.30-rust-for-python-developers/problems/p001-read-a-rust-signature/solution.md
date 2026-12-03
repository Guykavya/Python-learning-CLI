## Approach

Cut the text into four zones with `str` methods: the body (dropped), the name, the parameter list and the
return part. Everything is plain string work; no parser library is needed.

## Code

```python
def parse_signature(text):
    head = text.split("{")[0].strip()
    open_ = head.index("(")
    close = head.rindex(")")
    name = head[:open_].split()[1]
    inside = head[open_ + 1:close].strip()
    params = []
    if inside:
        for piece in inside.split(","):
            pname, ptype = piece.split(":", 1)
            params.append((pname.strip(), ptype.strip()))
    rest = head[close + 1:].strip()
    ret = rest[2:].strip() if rest.startswith("->") else None
    return name, params, ret
```

## Complexity

O(n) in the length of the text: each string method scans it a few times.

## Another way

A regular expression such as `fn\s+(\w+)\s*\((.*?)\)\s*(?:->\s*(.+?))?\s*(?:\{.*)?$` does the same in one
line, but it is harder to read and to debug. A real parser (the `syn` crate in Rust, `ast` in Python) is the
right tool once types may contain commas and nested brackets.
