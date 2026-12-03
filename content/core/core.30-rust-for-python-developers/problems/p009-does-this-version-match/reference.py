def _numbers(text):
    return [int(p) for p in text.split(".")]


def _pad(numbers):
    return tuple(numbers + [0] * (3 - len(numbers)))


def _bump(given, index):
    head = given[:index] + [given[index] + 1]
    return tuple(head + [0] * (3 - len(head)))


def _part_matches(part, version):
    if part == "*":
        return True
    for op in (">=", "<=", ">", "<", "="):
        if part.startswith(op):
            bound = _pad(_numbers(part[len(op):].strip()))
            return {
                ">=": version >= bound, "<=": version <= bound, ">": version > bound,
                "<": version < bound, "=": version == bound,
            }[op]
    if part.startswith("~"):
        given = _numbers(part[1:].strip())
        index = 0 if len(given) == 1 else 1
    else:
        given = _numbers(part[1:].strip() if part.startswith("^") else part)
        index = len(given) - 1
        for i, n in enumerate(given):
            if n != 0:
                index = i
                break
    return _pad(given) <= version < _bump(given, index)


def matches(req, version):
    v = tuple(int(p) for p in version.split("."))
    return all(_part_matches(part.strip(), v) for part in req.split(","))
