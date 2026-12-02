## Hint 1

Only the interval matters, not the point estimate. Write the three cases as comparisons of `lo` and `hi` with 0, in an order that cannot overlap.

## Hint 2

```text
point, lo, hi = skill_ci(bt_model, bt_base)      (re-raise a ValueError with the name in front)
if lo > 0: "beats";  elif hi < 0: "worse";  else: "no better"
```
