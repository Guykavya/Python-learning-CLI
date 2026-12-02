import math


def dcg(hits):
    return float(sum(hits))


def user_metrics(rec, relevant, k):
    return {"precision": 0.0, "recall": 0.0, "hit": 0.0, "ndcg": 0.0}
