## Hint 1

The Beta prior is conjugate: updating just adds the number of successes to `a` and the number of failures to `b`. Which `scipy.stats.beta` function turns a probability like 0.025 into a value of `p`?

## Hint 2

```text
pa = a + x;  pb = b + (n - x);  mean = pa/(pa + pb)
ci = beta.ppf([0.025, 0.975], pa, pb)
```
