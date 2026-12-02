## Hint 1

`R` is a ratio of two sums, so it is a function of two sample means, `mean(C) / mean(V)`. The delta method propagates the variance and covariance of those two means into the variance of the ratio. Which three numbers do you need, and what is the divisor?

## Hint 2

```text
R = sum(c)/sum(v)
variance of the ratio of means = (var(c) - 2 R cov(c, v) + R^2 var(v)) / n / mean(v)^2          (ddof = 1)
se = sqrt(that)
```
