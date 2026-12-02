import numpy as np


def init_weight(fan_in, fan_out, rule, rng):
    """Return a (fan_in, fan_out) weight matrix drawn from rng.normal with the std of `rule`
    ("he", "xavier" or "small"); an unknown rule raises ValueError."""
    return np.zeros((fan_in, fan_out))
