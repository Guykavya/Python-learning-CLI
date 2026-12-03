## Hint 1

Turn it around: which commits are **kept**? Every ref value and every reflog entry is a starting point; everything
reachable from any of them is kept. One ancestor walk per starting point, and a union of the results. What is left
of the graph's keys is the answer.

## Hint 2

```
starts = list(refs.values()) + reflog
kept = empty set
for start in starts:
    kept = kept | ancestors(graph, start)
return sorted(set(graph) - kept)
```
