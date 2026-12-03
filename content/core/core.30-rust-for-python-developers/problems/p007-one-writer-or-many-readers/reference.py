def check_borrows(statements):
    live = {}
    bad = []
    for index, st in enumerate(statements, start=1):
        if st[0] == "end":
            live.pop(st[1], None)
            continue
        kind, name, target = st
        others = [mutable for (t, mutable) in live.values() if t == target]
        if kind == "borrow":
            conflict = any(others)
        else:
            conflict = len(others) > 0
        if conflict:
            bad.append(index)
        else:
            live[name] = (target, kind == "borrow_mut")
    return bad
