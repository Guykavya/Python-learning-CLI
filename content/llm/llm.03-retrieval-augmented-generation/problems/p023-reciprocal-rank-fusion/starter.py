def rrf(rankings, k=60):
    scores = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking):
            scores[item] = max(scores.get(item, 0.0), 1.0 / (k + rank))
    return sorted(scores.items(), key=lambda p: -p[1])
