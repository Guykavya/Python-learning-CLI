# Sample size by formula

Chapter section 4.2. For a two-sided test at level `α` and power `1 − β`, the sample size **per arm** is, for two proportions `p₁` (control) and `p₂ = p₁ + δ` (treatment),

```text
n = (z_{1−α/2} + z_{1−β})² · [ p₁(1−p₁) + p₂(1−p₂) ] / δ²
```

and for a continuous metric with standard deviation `σ` and an absolute effect `δ`

```text
n = 2 · (z_{1−α/2} + z_{1−β})² · σ² / δ²
```

Write `n_per_arm_prop(p1, delta, alpha=0.05, power=0.8)` and `n_per_arm_mean(sigma, delta, alpha=0.05, power=0.8)`, both returning the (unrounded) float. `z_q` is `scipy.stats.norm.ppf(q)`. Raise `ValueError` if `delta` is 0, `sigma` is not positive, or the rates are outside (0, 1).

The tests compare with `statsmodels.stats.power.NormalIndPower().solve_power` (within 1% for proportions, because statsmodels uses an arcsine effect size; to 4 digits for means) and check the rule that matters most: **halving the effect quadruples the sample**.

## Example

```text
n_per_arm_prop(0.10, 0.01)   ->  14,748.0    (a 10% relative lift on a 10% base: about 15,000 users per arm)
n_per_arm_prop(0.10, 0.005)  ->  57,759.9
```
