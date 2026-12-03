import math


def billed_minutes(jobs, multipliers):
    total = 0
    for runner, seconds in jobs:
        if seconds < 0:
            raise ValueError(f"negative duration for {runner!r}: {seconds}")
        total += math.ceil(seconds / 60) * multipliers[runner]
    return total
