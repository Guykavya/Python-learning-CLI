# The Pareto front

Chapter sections 8.1 to 8.3. With three budgets (size, latency, accuracy) there is rarely one "best" model. A candidate is worth
considering only if no other candidate is **at least as good on everything and strictly better on something**. Those candidates form
the **Pareto front**. Then you pick from the front with the constraints of your product.

`solution.py` contains the dataclass `Row(name, size_kb, acc, p50_ms, p95_ms)`. Write:

1. `dominates(a, b, acc_tol=0.0)`: true when `a` is no worse than `b` on all three (`a.size_kb <= b.size_kb`, `a.p50_ms <= b.p50_ms`,
   `a.acc >= b.acc - acc_tol`) **and** strictly better on at least one (`a.size_kb < b.size_kb`, or `a.p50_ms < b.p50_ms`, or
   `a.acc > b.acc + acc_tol`). The tolerance says "differences of accuracy smaller than this are noise" (section 2.3).
2. `pareto_front(rows, acc_tol=0.0)`: the rows that no **other** row dominates, in their original order. Do not modify the input list.
3. `choose(rows, min_acc, max_p95_ms=None, max_size_kb=None)`: among the rows with `acc >= min_acc`, `p95_ms <= max_p95_ms` and
   `size_kb <= max_size_kb` (a limit that is `None` is not applied), return the one with the **smallest file**; ties go to the lower
   `p95_ms`. Return `None` when nothing qualifies.

Equal rows do not dominate each other (nothing is strictly better).

## Example

```python
A = Row("fp32", 4400, 0.98, 0.60, 0.90)
C = Row("pruned", 4400, 0.97, 0.60, 0.90)      # same size and speed, lower accuracy
dominates(A, C)                                 # True
```
