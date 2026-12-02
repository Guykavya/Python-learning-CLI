## Approach

A paired comparison is a one-sample test on the differences. Its standard error is `std / sqrt(n)`; `t` says how many standard errors the mean difference is away from 0.

## Code

```python
import math


def paired_fold_diff(a_scores, b_scores):
    d = [a - b for a, b in zip(a_scores, b_scores)]
    n = len(d)
    mean = sum(d) / n
    std = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
    if std == 0:
        t = 0.0 if mean == 0 else math.copysign(math.inf, mean)
    else:
        t = mean / (std / math.sqrt(n))
    return {"mean": mean, "std": std, "t": t}
```

## Cost

One pass over the folds.

## Another way

`scipy.stats.ttest_rel(a, b)` gives the same statistic and a p-value. Keep in mind that fold scores are **not independent** (the training sets overlap), so the p-value is optimistic: treat `t` as a rough yardstick (ds.04 section 8), repeat the cross-validation with other splits when a decision depends on it.
