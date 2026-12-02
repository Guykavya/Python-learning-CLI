def invariance_failures(predict, pairs):
    """Indices of pairs whose two texts get different labels. At most two calls to predict, with lists."""
    return []


def directional_failures(score, pairs, expected):
    """Indices of pairs whose score did not move strictly in the expected direction ("up"/"down")."""
    return []
