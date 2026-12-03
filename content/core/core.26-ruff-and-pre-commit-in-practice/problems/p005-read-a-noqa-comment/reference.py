import re

NOQA = re.compile(r"^#\s*noqa(?:\s*:\s*(?P<codes>.*))?$", re.IGNORECASE)
CODE = re.compile(r"[A-Z]+[0-9]+$")


def comment_start(line):
    """Index of the first '#' that is not inside a quoted string, or -1."""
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
    """None (no directive), "all" (blanket) or a set of codes."""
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
