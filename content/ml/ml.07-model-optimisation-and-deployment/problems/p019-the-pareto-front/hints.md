## Hint 1

Write the definition of `dominates` as two separate questions: "is `a` no worse than `b` everywhere?" and "is `a` strictly better somewhere?".
Why do you need both? What happens with two identical rows if you ask only the first?

## Hint 2

`pareto_front` keeps a row if **no other** row dominates it. A row must not be compared with itself (use identity, `o is not r`, or
skip equal positions). `choose` is a filter followed by a minimum with a tuple key.

## Hint 3

```text
dominates: no_worse = size<=, p50<=, acc >= b.acc - tol;  better = size<, or p50<, or acc > b.acc + tol;  return no_worse and better
pareto_front: [r for r in rows if not any(dominates(o, r, tol) for o in rows if o is not r)]
choose: ok = [r for r in rows if r.acc >= min_acc and (limit is None or r.p95 <= limit) and ...]
        return min(ok, key=lambda r: (r.size_kb, r.p95_ms)) if ok else None
```
