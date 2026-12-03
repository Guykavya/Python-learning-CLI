## Hint 1

Two separate questions. **Which** commits? A set difference of two ancestor sets (what if `remote` is `None`?).
**In which order?** A set has no order, but the graph dict does: walk over the dict's keys in reverse and keep the
ones that are in your set.

## Hint 2

```
mine = ancestors(graph, local)
theirs = ancestors(graph, remote) if remote is not None else empty set
wanted = mine - theirs
result = [c for c in reversed(list(graph)) if c in wanted]
```
