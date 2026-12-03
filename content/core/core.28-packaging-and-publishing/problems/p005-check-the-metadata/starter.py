import re
import tomllib

REQUIRED = ["name", "version", "description", "readme", "requires-python", "license"]
VERSION = re.compile(r"v?\d+(?:\.\d+)*(?:[-_.]?(?:a|b|rc)[-_.]?\d+)?(?:\.post\d+)?(?:\.dev\d+)?")


def check_metadata(text):
    """Return a sorted list of problems found in the [project] table of a pyproject.toml text."""
    # TODO: 1) tomllib.loads (do not catch its error)   2) "missing <key>" for each required key
    #       3) "bad version <repr>" if the version is present but invalid   4) sorted result
    return None
