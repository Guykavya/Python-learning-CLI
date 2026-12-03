## Approach

Reachability from many starting points at once, as in chapter section 7.5: union the ancestor sets of every ref and
every reflog entry, then subtract that from all commits. The reflog counts exactly like a ref here; that is the
whole reason a deleted branch or a reset can be undone for a while.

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


def unreachable(graph, refs, reflog):
    kept = set()
    for start in list(refs.values()) + list(reflog):
        kept |= ancestors(graph, start)
    return sorted(set(graph) - kept)
```

## Complexity

As written, one walk per start: O(S * (V + E)) for `S` starts. Sharing one `seen` set across all starts (a single
walk with all starts on the stack at the beginning) makes it O(V + E), which is what git does.

## Another way

Put all the starts on one stack and run a single walk:
`stack = list(refs.values()) + list(reflog)`, then the usual loop. Every commit is visited at most once in total.
In real git, `git fsck --unreachable --no-reflogs` shows the answer **without** the reflog as a start (section 7.4),
and `git gc` also waits until unreachable objects are old enough (`gc.pruneExpire`, two weeks by default).
