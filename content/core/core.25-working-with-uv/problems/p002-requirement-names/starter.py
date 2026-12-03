import tomllib


def requirement_name(spec):
    """Normalised package name of one dependency spec."""
    # TODO: take the leading name characters, then lower-case and normalise - _ .
    return None


def dependency_names(text):
    """Sorted normalised names from [project] dependencies of a pyproject.toml string."""
    # TODO: tomllib.loads(text), read the list, return the sorted names
    return None
