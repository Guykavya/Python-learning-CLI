from collections import Counter


def accuracy(pred, y):
    """Share of equal positions. ValueError on different or zero lengths."""
    if len(pred) != len(y) or len(y) == 0:
        raise ValueError("pred and y must have the same, non-zero length")
    return sum(p == t for p, t in zip(pred, y)) / len(y)


def majority_baseline(y_train, y_test):
    """Accuracy on y_test of always predicting the most common TRAINING label (smallest on a tie)."""
    counts = Counter(y_train)
    best = max(counts.values())
    label = min(l for l, c in counts.items() if c == best)
    return accuracy([label] * len(y_test), y_test)


def keyword_baseline(texts, pos_words, neg_words):
    """One prediction per text: 1 if more positive words, 0 if more negative words, 1 on a tie."""
    preds = []
    for t in texts:
        words = [w.strip(".,!?") for w in t.lower().split()]
        score = sum(w in pos_words for w in words) - sum(w in neg_words for w in words)
        preds.append(0 if score < 0 else 1)
    return preds
