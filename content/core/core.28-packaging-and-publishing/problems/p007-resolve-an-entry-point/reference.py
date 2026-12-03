import tomllib


def parse_scripts(text):
    return dict(tomllib.loads(text).get("project", {}).get("scripts", {}))


def resolve(spec):
    module, colon, attr = spec.partition(":")
    parts = module.split(".")
    if not colon or not all(p.isidentifier() for p in parts) or not attr.isidentifier():
        raise ValueError(f"not a valid entry point: {spec!r}")
    return module, attr
