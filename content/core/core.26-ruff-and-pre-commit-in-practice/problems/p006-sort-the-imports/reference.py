def sort_imports(lines, stdlib, third_party):
    groups = [[], [], []]
    seen = set()
    for line in lines:
        if not line.strip():
            continue
        tokens = line.split()
        if tokens[0] not in ("import", "from") or len(tokens) < 2:
            raise ValueError(f"not an import line: {line!r}")
        if line in seen:
            continue
        seen.add(line)
        module = tokens[1]
        top = module.split(".")[0]
        if top in stdlib:
            index = 0
        elif top in third_party:
            index = 1
        else:
            index = 2
        groups[index].append((tokens[0] == "from", module.lower(), line))
    result = []
    for group in groups:
        if not group:
            continue
        if result:
            result.append("")
        group.sort(key=lambda item: (item[0], item[1]))
        result.extend(item[2] for item in group)
    return result
