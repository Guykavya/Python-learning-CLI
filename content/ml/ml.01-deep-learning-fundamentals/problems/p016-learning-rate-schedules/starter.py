import math


def step_decay(t, lr0=0.1, drop=0.5, every=30):
    return lr0          # TODO: drop by `drop` every `every` steps


def cosine(t, T=100, lr0=0.1, lr_min=0.0):
    return lr0          # TODO: half a cosine from lr0 to lr_min


def warmup_cosine(t, T=100, warm=10, lr0=0.1):
    return lr0          # TODO: linear warm-up, then cosine
