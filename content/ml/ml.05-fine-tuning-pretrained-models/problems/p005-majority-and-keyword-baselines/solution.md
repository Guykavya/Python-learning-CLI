## Approach

The majority baseline is a constant predictor learned from the training labels. The keyword baseline is a hand-written rule:
positive minus negative word counts, with a fixed tie rule so it is deterministic.

## Code

```python
from collections import Counter


def accuracy(pred, y):
    if len(pred) != len(y) or len(y) == 0:
        raise ValueError("pred and y must have the same, non-zero length")
    return sum(p == t for p, t in zip(pred, y)) / len(y)


def majority_baseline(y_train, y_test):
    counts = Counter(y_train)
    best = max(counts.values())
    label = min(l for l, c in counts.items() if c == best)
    return accuracy([label] * len(y_test), y_test)


def keyword_baseline(texts, pos_words, neg_words):
    preds = []
    for t in texts:
        words = [w.strip(".,!?") for w in t.lower().split()]
        score = sum(w in pos_words for w in words) - sum(w in neg_words for w in words)
        preds.append(0 if score < 0 else 1)
    return preds
```

## Complexity

`O(total words)` for the keyword rule, `O(n)` for the majority baseline.

## Another way

`sklearn.dummy.DummyClassifier(strategy="most_frequent")` is the majority baseline with the scikit-learn interface; the chapter's
stronger baseline is TF-IDF + logistic regression, which learns the keyword weights instead of using a hand-made list.
