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
