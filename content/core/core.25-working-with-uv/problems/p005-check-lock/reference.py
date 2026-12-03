def version_tuple(text):
    parts = [int(piece) for piece in text.strip().split(".")]
    while len(parts) > 1 and parts[-1] == 0:
        parts.pop()
    return tuple(parts)


def split_spec(spec):
    spec = spec.strip()
    end = 0
    while end < len(spec) and (spec[end].isalnum() or spec[end] in "-_."):
        end += 1
    name = spec[:end].lower().replace("_", "-").replace(".", "-")
    while "--" in name:
        name = name.replace("--", "-")
    rest = spec[end:].strip()
    conditions = [c.strip() for c in rest.split(",")] if rest else []
    return name, conditions


def condition_holds(condition, have):
    for op in ("==", ">=", "<"):
        if condition.startswith(op):
            want = version_tuple(condition[len(op):])
            if op == "==":
                return have == want
            if op == ">=":
                return have >= want
            return have < want
    raise ValueError("unknown condition: " + condition)


def check_lock(deps, locked):
    bad = []
    for spec in deps:
        name, conditions = split_spec(spec)
        if name not in locked:
            bad.append(name)
            continue
        have = version_tuple(locked[name])
        if not all(condition_holds(c, have) for c in conditions):
            bad.append(name)
    return sorted(bad)
