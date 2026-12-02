import math


def paired_fold_diff(a_scores, b_scores):
    d = [a - b for a, b in zip(a_scores, b_scores)]
    n = len(d)
    mean = sum(d) / n
    std = math.sqrt(sum((x - mean) ** 2 for x in d) / (n - 1))
    if std == 0:
        t = 0.0 if mean == 0 else math.copysign(math.inf, mean)
    else:
        t = mean / (std / math.sqrt(n))
    return {"mean": mean, "std": std, "t": t}
