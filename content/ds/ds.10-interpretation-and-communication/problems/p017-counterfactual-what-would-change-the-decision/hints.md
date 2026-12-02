## Hint 1

Build the candidate values per feature first (the grid from today's value down to the floor, without today's value). Then loop over the number of changed features `k = 1, 2, …`, over combinations of `k` features and over the product of their candidate values. Why must the loop over `k` stop at the first `k` that has a valid candidate, instead of looking at all of them?

## Hint 2

```text
p0 = proba(x);  if p0 < cutoff: return p0, None
for k in 1..max_features:  best = None
    for combo in combinations(actionable features, k):  for vals in product(candidates of each):
        z = x with the combo set to vals;  if proba(z) < cutoff: cost = sum |new - old| / scale;  keep the cheapest
    if best: return p0, best
return p0, None
```
