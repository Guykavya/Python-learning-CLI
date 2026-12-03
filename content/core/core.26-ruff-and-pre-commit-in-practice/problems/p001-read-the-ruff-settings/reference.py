import tomllib


def ruff_settings(text):
    data = tomllib.loads(text)
    ruff = data.get("tool", {}).get("ruff", {})
    lint = ruff.get("lint", {})
    return ruff.get("line-length", 88), lint.get("select", []), lint.get("ignore", [])
