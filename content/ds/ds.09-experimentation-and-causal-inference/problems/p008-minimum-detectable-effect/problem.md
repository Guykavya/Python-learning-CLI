# Minimum detectable effect

Chapter section 4.5. Often traffic is the constraint and the question is the reverse of problem p006: "given `n` users per arm, what is the **smallest absolute lift** the test can detect with the chosen power?"

Write `mde_prop(p1, n, alpha=0.05, power=0.8)`: the `δ > 0` for which `n_per_arm_prop(p1, δ, alpha, power) = n`, where

```text
n_per_arm_prop(p1, δ) = (z_{1−α/2} + z_{1−β})² · [ p₁(1−p₁) + (p₁+δ)(1−p₁−δ) ] / δ²
```

You may solve it by **bisection** (the formula decreases as `δ` grows), by a fixed-point iteration `δ ← (z_a + z_b) · sqrt([p₁(1−p₁) + (p₁+δ)(1−p₁−δ)] / n)` or any other method that is accurate to 0.1% (a relative error below 0.001). Include your own copy of `n_per_arm_prop`. Raise `ValueError` if `n` is not positive.

## Example (chapter, base 10%, 40,000 eligible users a day, split in two arms)

```text
1 week: 140,000 per arm -> MDE 0.0032 (3.2% relative)       4 weeks: 560,000 -> 0.0016
2 weeks: 280,000 -> 0.0023                                    8 weeks: 1,120,000 -> 0.0011
```
