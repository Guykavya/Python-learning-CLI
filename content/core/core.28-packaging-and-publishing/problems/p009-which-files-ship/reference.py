from fnmatch import fnmatchcase


def matches(path, pattern):
    if pattern.endswith("/"):
        return path.startswith(pattern)
    return fnmatchcase(path, pattern)


def select_files(files, include, exclude):
    chosen = []
    for path in files:
        if any(matches(path, p) for p in include) and not any(matches(path, p) for p in exclude):
            chosen.append(path)
    return sorted(chosen)
