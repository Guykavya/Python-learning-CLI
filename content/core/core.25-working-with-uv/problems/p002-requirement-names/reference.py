import tomllib

NAME_CHARS = "-_."


def requirement_name(spec):
    raw = ""
    for ch in spec.strip():
        if ch.isalnum() or ch in NAME_CHARS:
            raw += ch
        else:
            break
    name = raw.lower().replace("_", "-").replace(".", "-")
    while "--" in name:
        name = name.replace("--", "-")
    return name


def dependency_names(text):
    specs = tomllib.loads(text)["project"].get("dependencies", [])
    return sorted(requirement_name(spec) for spec in specs)
