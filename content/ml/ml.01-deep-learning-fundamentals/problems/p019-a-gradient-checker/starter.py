import numpy as np


def grad_check(f, params, eps=1e-6):
    _, grads = f()
    # TODO: for every entry of every array, nudge it by +eps and -eps, compare with grads, restore it exactly
    return 0.0
