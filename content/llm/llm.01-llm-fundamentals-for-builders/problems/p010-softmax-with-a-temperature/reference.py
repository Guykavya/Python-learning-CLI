import math


def softmax(scores, temperature=1.0):
    if not scores:
        raise ValueError("scores must not be empty")
    if temperature < 0:
        raise ValueError("temperature must not be negative")
    m = max(scores.values())
    if temperature == 0:
        winners = [t for t, s in scores.items() if s == m]
        return {t: (1 / len(winners) if t in winners else 0.0) for t in scores}
    exps = {t: math.exp((s - m) / temperature) for t, s in scores.items()}
    z = sum(exps.values())
    return {t: e / z for t, e in exps.items()}
