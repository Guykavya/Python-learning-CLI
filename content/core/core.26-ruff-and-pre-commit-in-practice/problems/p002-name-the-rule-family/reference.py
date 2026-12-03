import re

FAMILIES = {
    "E": "pycodestyle-error",
    "W": "pycodestyle-warning",
    "F": "pyflakes",
    "I": "isort",
    "B": "bugbear",
    "UP": "pyupgrade",
}


def rule_family(code):
    match = re.fullmatch(r"([A-Z]+)([0-9]+)", code)
    if match is None:
        raise ValueError(f"not a rule code: {code!r}")
    prefix, number = match.groups()
    return FAMILIES.get(prefix, "unknown"), prefix, number
