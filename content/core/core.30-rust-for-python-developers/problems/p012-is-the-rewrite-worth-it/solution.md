## Approach

Compute the new time, then invert it. The only dangerous input is `fraction == 1` with an infinite speedup,
where the new time is exactly 0; return `math.inf` there. Validate the inputs first so that a nonsense profile
(`fraction = 1.5`) fails loudly instead of giving a plausible number.

## Code

```python
import math


def overall_speedup(fraction, speedup):
    if not 0 <= fraction <= 1:
        raise ValueError(f"fraction must be between 0 and 1, got {fraction}")
    if speedup <= 0:
        raise ValueError(f"speedup must be positive, got {speedup}")
    new_time = (1 - fraction) + fraction / speedup
    if new_time == 0:
        return math.inf
    return 1 / new_time


def worth_it(fraction, speedup, minimum):
    return overall_speedup(fraction, speedup) >= minimum
```

## Complexity

O(1).

## Another way

The same formula gives the **limit** `1 / (1 - fraction)` for any speedup: a part that is 10% of the time can never
give more than 1.11x, and a part that is 90% of the time never more than 10x. Print it next to your result when you
decide whether a rewrite is worth the cost of a second language.
