def parse_wheel_name(filename):
    """'greetkit-0.1.0-py3-none-any.whl' -> {'name': ..., 'version': ..., 'python': ..., 'abi': ..., 'platform': ...}"""
    # TODO: .whl suffix, 5 or 6 fields, no empty field; build key only for six fields
    return {}


def make_wheel_name(name, version, python="py3", abi="none", platform="any", build=None):
    """The inverse: hyphens of the name become underscores; the build tag goes after the version."""
    # TODO
    return ""
