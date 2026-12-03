def find_inline_comment(line):
    for index, ch in enumerate(line):
        if ch == "#" and index > 0 and line[index - 1] in " \t":
            return index
    return -1


def toml_string(text):
    return '"' + text.replace("\\", "\\\\").replace('"', '\\"') + '"'


def requirements_to_pyproject(text, name, version):
    specs = []
    warnings = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if line == "" or line.startswith("#"):
            continue
        cut = find_inline_comment(line)
        if cut != -1:
            line = line[:cut].strip()
        if line.startswith("-"):
            warnings.append("line " + str(number) + ": skipped '" + line + "'")
            continue
        specs.append(line)

    lines = [
        "[project]",
        "name = " + toml_string(name),
        "version = " + toml_string(version),
        'requires-python = ">=3.11"',
    ]
    if specs:
        lines.append("dependencies = [")
        for spec in specs:
            lines.append("    " + toml_string(spec) + ",")
        lines.append("]")
    else:
        lines.append("dependencies = []")
    return "\n".join(lines) + "\n", warnings
