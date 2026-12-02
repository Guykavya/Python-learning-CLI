import numpy as np


def top_errors(texts, probs, y, k):
    """At most k wrong predictions as dicts (index, text, label, pred, confidence), confidence high -> low, ties by index."""
    probs, y = np.asarray(probs), np.asarray(y)
    pred, conf = probs.argmax(1), probs.max(1)
    wrong = np.where(pred != y)[0].tolist()
    order = sorted(wrong, key=lambda i: (-conf[i], i))[:k]
    return [{"index": int(i), "text": texts[i], "label": int(y[i]), "pred": int(pred[i]), "confidence": float(conf[i])}
            for i in order]
