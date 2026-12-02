# Verify power by simulation

Chapter section 4.3. A formula is a claim; a simulation checks it. Run many experiments with a real lift of exactly the planned size and count how often the test rejects.

Write `simulate_power(p1, delta, n, sims=20_000, alpha=0.05, seed=0)`:

- `r = np.random.default_rng(seed)`; draw the successes of **all** simulated experiments at once: `x1 = r.binomial(n, p1, sims)` and `x2 = r.binomial(n, p1 + delta, sims)` (no Python loop over the simulations);
- for each simulated experiment compute the pooled z-statistic `z = (x2 − x1)/n / sqrt(pooled (1 − pooled) · 2/n)` with `pooled = (x1 + x2) / (2n)`;
- return the share of experiments with `|z| > norm.ppf(1 − alpha/2)` as a float. (If an experiment has `pooled` equal to 0 or 1 it does not reject.)

With `delta = 0` the result is the **false-positive rate**, which should be close to `alpha`. The tests check the planned sample size (power 0.8 ± 0.03), half of it, the false-positive rate, reproducibility, and speed (20,000 experiments in well under 5 seconds).

## Example (chapter)

```text
n = 57,760 per arm for a +0.005 lift on a 10% base:  simulated power 0.796 (target 0.80)
half the sample: 0.505 | half the true lift at the same n: 0.287 | no effect at all: 0.049
```
