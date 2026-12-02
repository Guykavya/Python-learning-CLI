## Hint 1

If you drew different random rows for the champion and for the candidate, what would the difference of their AUCs contain besides
the real gain? For two identical models, what should the difference be on every resample?

## Hint 2

One call of `rng.integers(0, n, n)` per resample gives the row indices; use that one array for **both** models. Which condition tells
you that a resample has only one class, and what do you do with it?

## Hint 3

```text
rng = default_rng(seed); gains = []
repeat n_boot: idx = rng.integers(0, n, n); if y[idx] has one class: continue
               gains.append(auc(y[idx], p_cand[idx]) - auc(y[idx], p_champ[idx]))
return float(mean), (float(2.5th percentile), float(97.5th percentile))
should_promote: promote = lower bound > min_gain
```
