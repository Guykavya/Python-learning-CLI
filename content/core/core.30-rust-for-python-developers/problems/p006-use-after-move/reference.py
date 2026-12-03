def check_moves(statements):
    valid = set()
    for index, st in enumerate(statements, start=1):
        kind = st[0]
        if kind == "let":
            valid.add(st[1])
        elif kind == "use":
            if st[1] not in valid:
                return index
        elif kind == "clone":
            if st[1] not in valid:
                return index
            valid.add(st[2])
        elif kind == "move":
            if st[1] not in valid:
                return index
            valid.remove(st[1])
            valid.add(st[2])
    return None
