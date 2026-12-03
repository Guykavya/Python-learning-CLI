## Approach

The plan of chapter section 5.3. The set difference gives the commits to consider (`onto..branch_tip`). The patch
ids of everything `onto` can reach are the changes that are already there. Walking first parents from the tip
lists the range newest first; reversing it gives the replay order; the filter drops the changes `onto` already has.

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
```

The loop always stops: a root commit is reachable from everything, so it is never in `to_replay`, and the walk
leaves the range before it would need a parent of a root.

## Complexity

O(V + E) for the ancestor walks, then O(k) for the `k` commits of the range.

## Another way

Real git can compute the same list with `git rev-list --reverse --cherry-pick --right-only onto...branch_tip`: the
three-dot range, minus the commits whose patch appears on the other side. With `--rebase-merges` it can also replay
merge commits, which needs a topological sort instead of the first-parent walk.
