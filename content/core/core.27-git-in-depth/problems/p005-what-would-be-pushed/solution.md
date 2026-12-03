## Approach

Compute the set exactly like `X..Y` in chapter section 3.2: the ancestors of `local` minus the ancestors of
`remote` (an empty set when the branch was never pushed). Then give it the order the statement defines: the graph
dict is oldest first, so walk its keys from the end and keep the commits that are in the set.

## Code

```python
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
```

## Complexity

O(V + E) for the two walks, plus O(V) for the ordered pass over the dict.

## Another way

Sort the set with a key: `order = {c: i for i, c in enumerate(graph)}`, then
`sorted(wanted, key=order.get, reverse=True)`. Same result. Real git orders `git log` by commit **date** (newest
first, and never a parent before its child); creation order plays that role here.
