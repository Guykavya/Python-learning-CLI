def accuracy(pred, y):
    """Share of equal positions. ValueError on different or zero lengths."""
    raise NotImplementedError("accuracy")


def majority_baseline(y_train, y_test):
    """Accuracy on y_test of always predicting the most common TRAINING label (smallest on a tie)."""
    raise NotImplementedError("majority_baseline")


def keyword_baseline(texts, pos_words, neg_words):
    """One prediction per text: 1 if more positive words, 0 if more negative words, 1 on a tie."""
    return [0 for _ in texts]
