import math


def dcg(hits):
    return sum(h / math.log2(p + 2) for p, h in enumerate(hits))


def user_metrics(rec, relevant, k):
    hits = [1 if item in relevant else 0 for item in list(rec)[:k]]
    n_rel = len(relevant)
    ideal = dcg([1] * min(n_rel, k))
    return {
        "precision": sum(hits) / k,
        "recall": sum(hits) / n_rel if n_rel else 0.0,
        "hit": float(sum(hits) > 0),
        "ndcg": dcg(hits) / ideal if ideal else 0.0,
    }
