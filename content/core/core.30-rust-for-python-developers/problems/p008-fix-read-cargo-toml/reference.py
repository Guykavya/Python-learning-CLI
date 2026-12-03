import tomllib


def read_deps(text):
    data = tomllib.loads(text)
    deps = {}
    for section in ("dependencies", "dev-dependencies"):
        for name, spec in data.get(section, {}).items():
            if isinstance(spec, str):
                deps[name] = spec
            else:
                deps[name] = spec.get("version", "*")
    return deps
