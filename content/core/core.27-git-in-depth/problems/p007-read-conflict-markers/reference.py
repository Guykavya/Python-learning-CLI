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
