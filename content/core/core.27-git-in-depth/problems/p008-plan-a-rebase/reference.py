def ancestors(graph, tip):
    seen = set()
    stack = [tip]
    while stack:
        commit = stack.pop()
        if commit not in seen:
            seen.add(commit)
            stack.extend(graph[commit])
    return seen


def rebase_plan(graph, patch, branch_tip, onto):
    to_replay = ancestors(graph, branch_tip) - ancestors(graph, onto)
    already = {patch[c] for c in ancestors(graph, onto)}
    order = []
    commit = branch_tip
    while commit in to_replay:
        order.append(commit)
        commit = graph[commit][0]
    order.reverse()
    return [c for c in order if patch[c] not in already]
