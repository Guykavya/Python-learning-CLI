import math


def softmax(scores, temperature=1.0):
    exps = {t: math.exp(s / temperature) for t, s in scores.items()}
    z = sum(exps.values())
    return {t: e / z for t, e in exps.items()}
