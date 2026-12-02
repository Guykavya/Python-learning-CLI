def invariance_failures(predict, pairs):
    """Indices of pairs whose two texts get different labels. At most two calls to predict, with lists."""
    a = list(predict([t for t, _ in pairs]))
    b = list(predict([c for _, c in pairs]))
    return [i for i, (x, z) in enumerate(zip(a, b)) if x != z]


def directional_failures(score, pairs, expected):
    """Indices of pairs whose score did not move strictly in the expected direction ("up"/"down")."""
    if len(expected) != len(pairs) or any(e not in ("up", "down") for e in expected):
        raise ValueError("expected must hold 'up' or 'down' for every pair")
    old = list(score([t for t, _ in pairs]))
    new = list(score([c for _, c in pairs]))
    return [i for i, (o, n, e) in enumerate(zip(old, new, expected))
            if (e == "up" and not n > o) or (e == "down" and not n < o)]
