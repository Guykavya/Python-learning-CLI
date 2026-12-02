def origins(n, initial, step, h):
    if initial < 1 or step < 1 or h < 1:
        raise ValueError("initial, step and h must be at least 1")
    out = list(range(initial, n - h + 1, step))
    if not out:
        raise ValueError("the series is too short for even one origin")
    return out
