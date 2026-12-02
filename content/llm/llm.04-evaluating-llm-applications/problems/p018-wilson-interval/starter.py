import math


def wilson_interval(successes, n, z=1.96):
    p = successes / n
    se = math.sqrt(p * (1 - p) / n)
    return (p - z * se, p + z * se)
