## Approach

The file name is the fields joined by `-`, plus `.whl`. To parse, remove the extension, split on `-`, check the
count (5 or 6) and that no field is empty, then pair the values with their keys. The build tag, when present, sits
in the third place. To build, join the fields in the same order, after turning the hyphens of the name into
underscores.

## Code

```python
def parse_wheel_name(filename):
    if not filename.endswith(".whl"):
        raise ValueError(f"not a wheel file name: {filename!r}")
    parts = filename[:-4].split("-")
    if len(parts) not in (5, 6):
        raise ValueError(f"expected 5 or 6 fields, got {len(parts)}: {filename!r}")
    if "" in parts:
        raise ValueError(f"empty field in {filename!r}")
    keys = ["name", "version", "python", "abi", "platform"]
    if len(parts) == 6:
        keys.insert(2, "build")
    return dict(zip(keys, parts))


def make_wheel_name(name, version, python="py3", abi="none", platform="any", build=None):
    fields = [name.replace("-", "_"), version]
    if build:
        fields.append(build)
    fields += [python, abi, platform]
    return "-".join(fields) + ".whl"
```

## Complexity

O(n) in the length of the name.

## Another way

`packaging.utils.parse_wheel_filename` returns the name, the version, the build tag and the set of tags, and
rejects bad names. The real specification also escapes other characters (runs of anything that is not a letter,
digit or dot become one underscore); the project name rule of this problem is the common case.
