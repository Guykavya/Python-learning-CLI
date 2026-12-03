## Approach

Set operations do the whole job, exactly as in chapter section 3.4. Intersect the two ancestor sets to get the
common ancestors. Every common ancestor removes, from the candidates, all the commits strictly behind it. Whatever
is left is not behind any other common ancestor: those are the best common ancestors. Return one of them; this
solution picks the smallest id with `min`, so that the same graph always gives the same answer.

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


def merge_base(graph, a, b):
    common = ancestors(graph, a) & ancestors(graph, b)
    best = set(common)
    for commit in common:
        best -= ancestors(graph, commit) - {commit}
    if not best:
        return None
    return min(best)
```

## Complexity

O(C * (V + E)) for `C` common ancestors: one ancestor walk per common ancestor. Fine for small graphs. Real git
walks both histories at the same time, newest first by commit date, and stops early.

## Another way

Walk from `a` and `b` together, breadth first, marking each commit with "reached from a" and "reached from b";
the first commits marked by both, that are not behind another such commit, are the answer. That is closer to what
git does and needs only one pass, but it is harder to get right than the set version.
