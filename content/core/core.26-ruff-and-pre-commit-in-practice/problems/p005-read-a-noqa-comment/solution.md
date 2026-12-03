## Approach

1. Find the comment start with a tiny state machine: `quote` is `None` outside a string, or the quote character
   inside one. A backslash inside a string skips the next character. The first `#` seen while `quote` is `None`
   begins the comment.
2. Match only the comment text against `^#\s*noqa(?:\s*:\s*(?P<codes>.*))?$` with `re.IGNORECASE`. Because of the
   `^`, text such as `# explain; noqa` does not match.
3. If the optional group did not take part, it is the blanket form. Otherwise split the code text on commas and
   whitespace, and keep words while they look like `[A-Z]+[0-9]+`. The upper-case pattern is **not**
   case-insensitive here, so `e501` stops the reading at once.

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
```

## Complexity

O(len(line)): one pass for the quotes, one regular-expression match and one split.

## Another way

You could split the line on `#` and test every piece, but then `"# noqa"` inside a string would count. A real
Python tokenizer (the `tokenize` module) finds comments exactly, and is what a production tool would use; the
hand-made scanner is enough for one line.
