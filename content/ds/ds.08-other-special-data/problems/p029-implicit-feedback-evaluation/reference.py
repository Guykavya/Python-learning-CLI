import numpy as np


def _hits(scores, seen, test_items, k, users):
    hits = []
    for u in users:
        s = np.where(seen[u], -np.inf, np.asarray(scores[u], dtype=float))
        top = np.argsort(-s, kind="stable")[:k]
        hits.append(bool(set(int(i) for i in top) & set(test_items[u])))
    return float(np.mean(hits)) if hits else 0.0


def hit_rate_at_k(scores, seen, test_items, k):
    users = [u for u, items in test_items.items() if len(items) > 0]
    return _hits(scores, seen, test_items, k, users)


def cold_hit_rate(scores, seen, test_items, k, max_train=3):
    users = [u for u, items in test_items.items() if len(items) > 0 and seen[u].sum() <= max_train]
    return _hits(scores, seen, test_items, k, users)
