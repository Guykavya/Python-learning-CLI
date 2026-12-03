def requirement_name(spec):
    raw = ""
    for ch in spec.strip():
        if ch.isalnum() or ch in "-_.":
            raw += ch
        else:
            break
    name = raw.lower().replace("_", "-").replace(".", "-")
    while "--" in name:
        name = name.replace("--", "-")
    return name


def add_dependency(deps, spec):
    new_name = requirement_name(spec)
    result = [old for old in deps if requirement_name(old) != new_name]
    result.append(spec)
    result.sort(key=requirement_name)
    return result
