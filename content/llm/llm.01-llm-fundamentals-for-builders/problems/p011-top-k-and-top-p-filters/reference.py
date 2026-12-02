def _ordered(dist):
    return sorted(dist.items(), key=lambda kv: (-kv[1], kv[0]))


def _normalise(items):
    z = sum(p for _, p in items)
    return {t: p / z for t, p in items}


def top_k(dist, k):
    if k < 1:
        raise ValueError("k must be at least 1")
    return _normalise(_ordered(dist)[:k])


def top_p(dist, p):
    if not 0 < p <= 1:
        raise ValueError("p must be in (0, 1]")
    kept, total = [], 0.0
    for t, pr in _ordered(dist):
        kept.append((t, pr))
        total += pr
        if total >= p - 1e-9:
            break
    return _normalise(kept)
