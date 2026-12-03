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
