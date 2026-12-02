## Approach

The formula says: the effect divided by the standard error of the difference must be `z_a + z_b` for the test to reject with the chosen power. Solving for `n` puts `δ²` in the denominator: **halving the effect you want to detect quadruples the sample**.

## Code

```python
from scipy import stats


def n_per_arm_prop(p1, delta, alpha=0.05, power=0.8):
    p2 = p1 + delta
    if delta == 0 or not (0 < p1 < 1) or not (0 < p2 < 1):
        raise ValueError("delta must be non-zero and both rates must lie in (0, 1)")
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return float((za + zb) ** 2 * (p1 * (1 - p1) + p2 * (1 - p2)) / delta ** 2)


def n_per_arm_mean(sigma, delta, alpha=0.05, power=0.8):
    if delta == 0 or sigma <= 0:
        raise ValueError("delta must be non-zero and sigma positive")
    za, zb = stats.norm.ppf(1 - alpha / 2), stats.norm.ppf(power)
    return float(2 * (za + zb) ** 2 * sigma ** 2 / delta ** 2)
```

## Cost

`O(1)`.

## Another way

The chapter's table (base 10%): a 20% relative lift needs 3,838 users per arm, 10% needs 14,748, 5% needs 57,760, 2% needs 356,331 and 1% needs 1,419,070. Detecting a 1% relative lift on a 10% base needs more than a million users per arm.
