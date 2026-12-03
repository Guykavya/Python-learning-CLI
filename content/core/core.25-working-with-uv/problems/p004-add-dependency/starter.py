def requirement_name(spec):
    """Normalised package name of a spec such as 'Typing_Extensions>=4' -> 'typing-extensions'."""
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
    """Return a new sorted list in which spec replaces any entry with the same package name."""
    # TODO: drop the old entry with the same normalised name, add spec, sort by name
    return None
