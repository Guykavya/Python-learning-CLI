## Hint 1

Two quantiles of the standard normal distribution: one for the test (`1 − α/2`, two-sided) and one for the power. Which function of `scipy.stats.norm` gives a quantile?

## Hint 2

```text
za = norm.ppf(1 - alpha/2);  zb = norm.ppf(power)
props: (za + zb)**2 * (p1*(1-p1) + p2*(1-p2)) / delta**2        means: 2*(za + zb)**2 * sigma**2 / delta**2
```
