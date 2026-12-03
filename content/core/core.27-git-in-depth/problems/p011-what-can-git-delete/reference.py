def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


def unreachable(graph, refs, reflog):
    kept = set()
    for start in list(refs.values()) + list(reflog):
        kept |= ancestors(graph, start)
    return sorted(set(graph) - kept)
