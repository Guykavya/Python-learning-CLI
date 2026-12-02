def _norm(text):
    """Lower case, runs of whitespace collapsed to one space, no leading or trailing space."""
    return " ".join(text.lower().split())


def count_overlap(train_texts, other_texts):
    """How many texts in other_texts (every occurrence) also occur, normalised, in train_texts."""
    seen = {_norm(t) for t in train_texts}
    return sum(_norm(t) in seen for t in other_texts)


def leaked_texts(train_texts, other_texts):
    """Sorted list of the distinct normalised texts found in both."""
    seen = {_norm(t) for t in train_texts}
    return sorted({_norm(t) for t in other_texts} & seen)
