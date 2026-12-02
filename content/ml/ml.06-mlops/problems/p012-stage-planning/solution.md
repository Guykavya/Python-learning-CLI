## Approach

Two ideas: a **topological order** and **staleness propagation**. We first turn the stage list into a graph (stage A -> stage B when B
reads a file A writes) and order all stages with Kahn's method: repeatedly place the first written stage whose upstream stages are all
placed; if none is ready, the rest contain a cycle, and we name the stages that can reach themselves. Then one pass over that order
marks a stage stale when one of its own files changed or an upstream stage is stale; since upstream stages come first, one pass is
enough (compare the many passes of the previous problem's loop).

## Code

The core of the solution:

```python
upstream = {n: {producer[d] for d in stages[n]["deps"] if d in producer} for n in names}
order, placed = [], set()
while len(order) < len(names):
    ready = [n for n in names if n not in placed and upstream[n] <= placed]
    if not ready:
        raise ValueError(...)            # name stages that can reach themselves
    order.append(ready[0]); placed.add(ready[0])
stale = set()
for n in order:
    files = stages[n]["deps"] + stages[n]["outs"]
    if any(current_hashes.get(p) != lock.get(p) for p in files) or (upstream[n] & stale):
        stale.add(n)
return [n for n in order if n in stale]
```

## Complexity

`O(S^2 + F)` for `S` stages and `F` file entries with the simple ready-scan (a heap or a queue makes the order `O(S log S)`).

## Another way

Depth-first search with three colours (white, grey, black) finds the order and the cycle in one walk: reaching a grey node means a
back edge, so a cycle, and the grey stack is the cycle itself. Real DVC also compares the **command** and the **parameter values** of
each stage; add them to the files list as pseudo-paths (`"params:C"`) and the same code covers them.
