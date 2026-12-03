import tomllib


def parse_scripts(text):
    """Return {command: 'module:function'} from [project.scripts] of a pyproject.toml text."""
    # TODO: tomllib.loads, then .get("project", {}) and .get("scripts", {})
    return None


def resolve(spec):
    """'pkg.mod:func' -> ('pkg.mod', 'func'); anything malformed raises ValueError."""
    # TODO: partition at the first colon; every dotted part and the attribute must be identifiers
    return None
