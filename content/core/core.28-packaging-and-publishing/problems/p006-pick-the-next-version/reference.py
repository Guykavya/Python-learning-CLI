import re

CHANGES = {"breaking", "feature", "fix"}


def next_version(current, changes):
    match = re.fullmatch(r"(\d+)\.(\d+)\.(\d+)", current)
    if not match:
        raise ValueError(f"not a plain MAJOR.MINOR.PATCH release: {current!r}")
    unknown = [c for c in changes if c not in CHANGES]
    if unknown:
        raise ValueError(f"unknown change {unknown[0]!r}: use breaking, feature or fix")
    if not changes:
        return current
    major, minor, patch = (int(n) for n in match.groups())
    if "breaking" in changes:
        level = "minor" if major == 0 else "major"
    elif "feature" in changes:
        level = "minor" if major >= 1 else "patch"
    else:
        level = "patch"
    if level == "major":
        return f"{major + 1}.0.0"
    if level == "minor":
        return f"{major}.{minor + 1}.0"
    return f"{major}.{minor}.{patch + 1}"
