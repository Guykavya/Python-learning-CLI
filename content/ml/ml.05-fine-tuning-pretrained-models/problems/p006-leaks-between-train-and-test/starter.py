def _norm(text):
    """Lower case, runs of whitespace collapsed to one space, no leading or trailing space."""
    return text


def count_overlap(train_texts, other_texts):
    """How many texts in other_texts (every occurrence) also occur, normalised, in train_texts."""
    raise NotImplementedError("count_overlap")


def leaked_texts(train_texts, other_texts):
    """Sorted list of the distinct normalised texts found in both."""
    raise NotImplementedError("leaked_texts")
