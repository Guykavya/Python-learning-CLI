import math

import numpy as np


def init_weight(fan_in, fan_out, rule, rng):
    if rule == "he":
        std = math.sqrt(2 / fan_in)
    elif rule == "xavier":
        std = math.sqrt(2 / (fan_in + fan_out))
    elif rule == "small":
        std = 0.01
    else:
        raise ValueError(f"unknown rule {rule!r}: use 'he', 'xavier' or 'small'")
    return rng.normal(0.0, std, (fan_in, fan_out))
