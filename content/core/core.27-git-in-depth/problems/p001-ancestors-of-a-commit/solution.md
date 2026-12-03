## Approach

A walk over the graph with a "to do" list (a stack) and a `seen` set, exactly as in chapter section 3.1. Start with
the tip. Take a commit from the stack; if it is new, remember it and push **all** its parents. The `seen` check is
what keeps the walk fast: in a history with merges, the same old commit is reachable along many paths, and without
the check you would walk it once per path (the number of paths can double with every merge).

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
```

## Complexity

O(V + E): each commit is added to `seen` once and each parent arrow is followed once.

## Another way

A recursive version: `def ancestors(graph, tip, seen=None)`, add the tip, then call itself for each parent that is
not yet in `seen`. It is shorter, but a long straight history (thousands of commits) can hit Python's recursion
limit; the stack version has no such limit.
