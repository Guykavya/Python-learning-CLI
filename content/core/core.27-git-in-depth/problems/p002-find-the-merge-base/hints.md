## Hint 1

Start with step 1: with `ancestors`, what single set operation gives the commits that both `a` and `b` can reach?
Then, for each commit in that set, which of the **other** common ancestors are behind it (its ancestors, minus
itself)? Those can never be the nearest.

## Hint 2

```
common = ancestors(a) & ancestors(b)
best = copy of common
for commit in common:
    best = best - (ancestors(commit) - {commit})
if best is empty: return None
return any element of best          (for example min(best), so the answer is repeatable)
```
