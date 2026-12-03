## Approach

Peel the graph like an onion. Keep the jobs not yet placed and the set of jobs already done. In every round, the ready
jobs are those whose needs are all done: they form the next level. If a round finds no ready job while jobs remain,
every remaining job waits for another remaining job, which is exactly a cycle (or a job behind one). Check unknown
names first, because an unknown name would otherwise look like a job that never becomes ready.

## Code

```python
def job_levels(jobs):
    remaining = {name: set(needs) for name, needs in jobs.items()}
    for name, needs in remaining.items():
        for other in sorted(needs):
            if other not in jobs:
                raise ValueError(f"job {name!r} needs unknown job {other!r}")
    levels, done = [], set()
    while remaining:
        ready = sorted(name for name, needs in remaining.items() if needs <= done)
        if not ready:
            raise ValueError("cycle between jobs: " + ", ".join(sorted(remaining)))
        levels.append(ready)
        done |= set(ready)
        for name in ready:
            del remaining[name]
    return levels
```

## Complexity

At most one round per job and each round scans the remaining jobs: O(n squared) in the worst case, which is fine for the
handful of jobs of a workflow. Kahn's algorithm with counters is O(n + edges).

## Another way

The same grouping is a **topological sort** (Kahn's algorithm) that records the round of each job. The standard library
has it: `graphlib.TopologicalSorter` with `prepare()`, then `get_ready()` and `done()` give the levels, and it raises
`graphlib.CycleError` for a cycle (convert it to `ValueError`). Another way is to compute the level of a job as
`1 + max(level of its needs)` with recursion and a "visiting" set to detect the cycle.
