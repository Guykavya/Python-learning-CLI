import re
import tomllib

REQUIRED = ["name", "version", "description", "readme", "requires-python", "license"]
VERSION = re.compile(r"v?\d+(?:\.\d+)*(?:[-_.]?(?:a|b|rc)[-_.]?\d+)?(?:\.post\d+)?(?:\.dev\d+)?")


def check_metadata(text):
    project = tomllib.loads(text).get("project", {})
    problems = [f"missing {key}" for key in REQUIRED if key not in project]
    if "version" in project:
        value = project["version"]
        if not (isinstance(value, str) and VERSION.fullmatch(value.lower())):
            problems.append(f"bad version {value!r}")
    return sorted(problems)
