## Approach

Round first, then multiply, then add: the rounding belongs to each job, because every job pays its own start-up and its own
round-up. `math.ceil(seconds / 60)` rounds up (0 stays 0); indexing the dict with `multipliers[runner]` raises `KeyError` for
an unknown runner without extra code. Check for negative seconds first, so a bad number is an error and not a negative bill.

## Code

```python
import math


def billed_minutes(jobs, multipliers):
    total = 0
    for runner, seconds in jobs:
        if seconds < 0:
            raise ValueError(f"negative duration for {runner!r}: {seconds}")
        total += math.ceil(seconds / 60) * multipliers[runner]
    return total
```

## Complexity

O(number of jobs).

## Another way

`-(-seconds // 60)` is the integer way to round up without importing anything (floor division of the negated value). The
design lesson: two jobs of 30 seconds cost 2 minutes, one job with two steps of 30 seconds costs 1, so **many tiny jobs
cost more than one job with several steps**, and a bigger matrix multiplies the cost. A tool that estimates a bill should
read the multipliers from the current billing page and not from code.
