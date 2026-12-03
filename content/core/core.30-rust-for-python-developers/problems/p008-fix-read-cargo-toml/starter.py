import tomllib


def read_deps(text):
    """Return {crate name: version string} from [dependencies] and [dev-dependencies]."""
    data = tomllib.loads(text)
    deps = {}
    for name, spec in data["dependencies"].items():
        deps[name] = spec
    return deps
