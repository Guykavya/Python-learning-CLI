def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


def merge_base(graph, a, b):
    common = ancestors(graph, a) & ancestors(graph, b)
    best = set(common)
    for commit in common:
        best -= ancestors(graph, commit) - {commit}
    if not best:
        return None
    return min(best)
