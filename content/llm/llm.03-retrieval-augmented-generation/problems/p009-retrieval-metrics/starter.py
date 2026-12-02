import math


def recall_at_k(ranking, relevant, k):
    return len(set(ranking[:k]) & relevant) / max(1, len(relevant))


def reciprocal_rank(ranking, relevant):
    return 0.0


def ndcg_at_k(ranking, relevant, k):
    return 0.0
