## Hint 1

Write the average of `n` errors `e_i = σ(√ρ c + √(1−ρ) u_i)`. The shared `c` does not average out; the private `u_i` do. What is the variance
of each part?

## Hint 2

```text
formula: rho*sigma**2 + (1 - rho)*sigma**2 / n
simulation: common (n_sims, 1), own (n_sims, n), errors = sigma*(sqrt(rho)*common + sqrt(1-rho)*own)
return errors.mean(axis=1).var()
```
