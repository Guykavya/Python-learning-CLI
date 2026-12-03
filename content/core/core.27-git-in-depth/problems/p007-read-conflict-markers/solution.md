## Approach

A small state machine over the lines. One helper, `_walk(text)`, does the parsing once and returns a list of
**pieces**: a plain string for a line outside any block, or an `(ours, theirs)` tuple for a block. Then
`parse_conflicts` keeps the tuples, and `resolve` turns every piece back into lines with the chosen side. Marker
lines only change the state; the labels after the seven characters are ignored.

## Code

```python
def _walk(text):
    pieces, state = [], "outside"
    ours, theirs = [], []
    for line in text.splitlines():
        if state == "outside" and line.startswith("<<<<<<<"):
            ours, theirs, state = [], [], "ours"
        elif state == "ours" and line.startswith("|||||||"):
            state = "base"
        elif state in ("ours", "base") and line == "=======":
            state = "theirs"
        elif state == "theirs" and line.startswith(">>>>>>>"):
            pieces.append((ours, theirs))
            state = "outside"
        elif state == "ours":
            ours.append(line)
        elif state == "theirs":
            theirs.append(line)
        elif state == "outside":
            pieces.append(line)
    if state != "outside":
        raise ValueError("a conflict block is not closed")
    return pieces


def parse_conflicts(text):
    return [piece for piece in _walk(text) if isinstance(piece, tuple)]


def resolve(text, side):
    if side not in ("ours", "theirs", "both"):
        raise ValueError(f"side must be 'ours', 'theirs' or 'both', not {side!r}")
    lines = []
    for piece in _walk(text):
        if isinstance(piece, str):
            lines.append(piece)
        else:
            ours, theirs = piece
            if side in ("ours", "both"):
                lines += ours
            if side in ("theirs", "both"):
                lines += theirs
    result = "\n".join(lines)
    if text.endswith("\n"):
        result += "\n"
    return result
```

## Complexity

O(n) for `n` lines: each line is looked at once.

## Another way

Use the index of each marker: find the `<<<<<<<` line, then `.index("=======", start)` and the next `>>>>>>>`, and
slice. It works, but it gets messy with the optional diff3 part and with unclosed blocks; the state machine handles
both with one extra state.
