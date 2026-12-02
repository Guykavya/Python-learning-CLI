## Approach

Prior `Beta(a, b)` behaves like `a − 1` earlier successes and `b − 1` earlier failures; the data add their own. The posterior is again a Beta, so the interval is exact (no sampling needed).

## Code

```python
from scipy import stats


def posterior(x, n, a=1.0, b=1.0):
    if n < 0 or not (0 <= x <= n) or a <= 0 or b <= 0:
        raise ValueError("need 0 <= x <= n and positive prior parameters")
    pa, pb = a + x, b + n - x
    return {"a": pa, "b": pb, "mean": pa / (pa + pb),
            "ci_low": float(stats.beta.ppf(0.025, pa, pb)), "ci_high": float(stats.beta.ppf(0.975, pa, pb))}
```

## Cost

`O(1)`.

## Another way

The chapter's check with 60 users per arm (7 against 12 conversions): a flat prior believes the 8-point lift (P(better) 0.89, mean lift +0.081), an informative `Beta(10, 90)` shrinks it (0.81, +0.031). That shrinkage is a feature (small experiments overstate effects) as long as the prior is defensible and disclosed.
