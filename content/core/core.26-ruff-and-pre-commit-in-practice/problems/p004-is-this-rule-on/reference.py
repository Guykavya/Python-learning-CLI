def longest(code, prefixes):
    best = -1
    for prefix in prefixes:
        if code.startswith(prefix) and len(prefix) > best:
            best = len(prefix)
    return best


def is_selected(code, select, ignore):
    return longest(code, select) > longest(code, ignore)
