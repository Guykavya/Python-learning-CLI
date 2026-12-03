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
