# Why averaging helps: a measurement

Chapter section 7.4. If `n` trees each have prediction variance `σ²` and every pair of trees has correlation `ρ`, the average of the trees has
variance

```text
Var(average) = ρ σ² + (1 − ρ) σ² / n
```

More trees shrink only the second term. The first term, `ρσ²`, stays however many trees you add: that is why a forest also needs the trees
to be **different** (low `ρ`).

Write two functions:

1. `variance_of_average(n_trees, rho, sigma)`: the formula.
2. `simulate_variance(n_trees, rho, sigma, n_sims, seed)`: build `n_sims` draws of `n_trees` correlated "tree errors" and return the
   variance (`ddof=0`) of their average. Use `r = np.random.default_rng(seed)`, one shared part `common` of shape `(n_sims, 1)` and one
   private part `own` of shape `(n_sims, n_trees)`, both standard normal, and
   `errors = sigma * (np.sqrt(rho) * common + np.sqrt(1 - rho) * own)`. Every pair then has correlation `ρ`.

## Example

```text
variance_of_average(1, 0.3, 2.0)    -> 4.0      (one tree: σ²)
variance_of_average(100, 0.3, 2.0)  -> 1.228    (0.3·4 + 0.7·4/100)
variance_of_average(10**9, 0.3, 2.0) -> about 1.2: the floor ρσ²
```
