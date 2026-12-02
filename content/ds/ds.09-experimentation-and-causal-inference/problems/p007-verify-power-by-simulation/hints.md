## Hint 1

`r.binomial(n, p, sims)` returns one success count for each of `sims` experiments. Which operations on whole arrays give a z-statistic per experiment?

## Hint 2

```text
x1 = binomial(n, p1, sims); x2 = binomial(n, p1 + delta, sims)
pooled = (x1 + x2)/(2n);  z = (x2 - x1)/n / sqrt(pooled (1 - pooled) 2/n)
return mean(|z| > norm.ppf(1 - alpha/2))
```
