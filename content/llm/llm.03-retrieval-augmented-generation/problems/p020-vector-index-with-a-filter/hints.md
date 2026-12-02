## Hint 1

Normalise once in `__init__`. In `search`: one matrix-vector product gives every similarity. How can a filter be applied so that `argsort` never puts a filtered-out vector in the top `k`?

## Hint 2

```text
sims = self.vectors @ normalise(query);  if allowed is not None: sims = np.where(allowed, sims, -np.inf)
order = np.argsort(-sims, kind="stable")[:k];  return [(int(i), float(sims[i])) for i in order if np.isfinite(sims[i])]
```
