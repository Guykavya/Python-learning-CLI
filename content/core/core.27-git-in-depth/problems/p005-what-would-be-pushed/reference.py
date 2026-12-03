def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


def commits_to_push(graph, local, remote):
    wanted = ancestors(graph, local)
    if remote is not None:
        wanted -= ancestors(graph, remote)
    return [commit for commit in reversed(list(graph)) if commit in wanted]
