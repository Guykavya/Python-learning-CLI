import math


def step_decay(t, lr0=0.1, drop=0.5, every=30):
    return lr0 * drop ** (t // every)


def cosine(t, T=100, lr0=0.1, lr_min=0.0):
    return lr_min + 0.5 * (lr0 - lr_min) * (1 + math.cos(math.pi * t / T))


def warmup_cosine(t, T=100, warm=10, lr0=0.1):
    if t < warm:
        return lr0 * (t + 1) / warm
    return cosine(t - warm, T - warm, lr0)
