import numpy as np


def adam_first_step(w, g, lr, wd_decoupled=0.0, betas=(0.9, 0.999), eps=1e-8):
    """One Adam step from zero state, plus decoupled weight decay lr * wd_decoupled * w. Return the new w."""
    return np.array(w, dtype=float)


def adam_run(w0, grad_fn, lr, steps, l2=0.0, wd=0.0, betas=(0.9, 0.999), eps=1e-8):
    """`steps` Adam steps from w0. l2: add l2 * w to the gradient. wd: decoupled decay. Return the final w."""
    return np.array(w0, dtype=float)
