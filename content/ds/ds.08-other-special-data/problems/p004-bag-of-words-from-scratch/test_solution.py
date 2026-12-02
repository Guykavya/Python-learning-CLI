import numpy as np
import pandas as pd
from scipy import sparse
from sklearn.feature_extraction.text import CountVectorizer

from solution import bow_scratch

import numpy as np
import pandas as pd
CLASS_WORDS = {
    "billing":  "invoice charge charged refund payment card billing receipt subscription price overcharged coupon renewal".split(),
    "login":    "password login log signin locked reset username verification email code otp access blocked".split(),
    "shipping": "delivery shipped courier tracking parcel package delayed address arrived warehouse dispatch shipment".split(),
    "bug":      "crash error freezes screen button loads slow bug broken update fails glitch stuck".split(),
}
SHARED = "account order app website customer please help issue problem support team".split()
FILLER = "the my i is a to and it for with on this that have has not can you we please thanks hello hi since today yesterday again".split()

def typo(w, r):
    """About 12% of longer words get a typing slip: swapped neighbours, a dropped letter or a doubled letter."""
    if len(w) > 4 and r.random() < 0.12:
        i = int(r.integers(1, len(w) - 2))
        kind = r.integers(3)
        if kind == 0:
            return w[:i] + w[i + 1] + w[i] + w[i + 2:]
        if kind == 1:
            return w[:i] + w[i + 1:]
        return w[:i] + w[i] + w[i:]
    return w

def make_tickets(n=2400, seed=0, agent_shortcut=None):
    """agent_shortcut: dict class -> probability that the ticket is handled by that class's 'usual' agent (a spurious signal)."""
    r = np.random.default_rng(seed)
    classes = list(CLASS_WORDS)
    agents = {"billing": "agent_asha", "login": "agent_ben", "shipping": "agent_chen", "bug": "agent_dev"}
    rows = []
    for _ in range(n):
        c = classes[r.integers(4)]
        other = classes[r.integers(4)]
        words = []
        for _ in range(r.integers(7, 16)):
            u = r.random()
            if u < 0.40:   words.append(r.choice(CLASS_WORDS[c]))
            elif u < 0.50: words.append(r.choice(CLASS_WORDS[other]))               # a second topic leaks in
            elif u < 0.65: words.append(r.choice(SHARED))
            else:          words.append(r.choice(FILLER))
        words = [typo(w, r) for w in words]
        text = " ".join(words).capitalize() + "."
        if agent_shortcut is not None:
            names = list(agents.values())
            a = agents[c] if r.random() < agent_shortcut else names[r.integers(4)]
            text += f" Handled by {a}"
        rows.append((text, c))
    return pd.DataFrame(rows, columns=["text", "label"])


def test_small_example():
    vocab, X = bow_scratch(["Refund my card payment", "refund refund"])
    assert vocab == ["card", "my", "payment", "refund"], "the vocabulary is the SORTED list of distinct lower-cased tokens."
    assert sparse.isspmatrix_csr(X) and X.shape == (2, 4), "return a csr_matrix of shape (documents, vocabulary)."
    assert np.array_equal(X.toarray(), [[1, 1, 1, 1], [0, 0, 0, 2]]), "X[i, j] = how often word j occurs in document i."


def test_one_letter_words_and_empty_documents():
    vocab, X = bow_scratch(["I a b", "", "Go go GO now"])
    assert vocab == ["go", "now"], "one-letter tokens are not part of the vocabulary."
    assert np.array_equal(X.toarray(), [[0, 0], [0, 0], [3, 1]]), "a document without tokens is a row of zeros."


def test_equals_count_vectorizer_on_the_tickets():
    docs = make_tickets(400, seed=1)["text"]
    cv = CountVectorizer().fit(docs)
    vocab, X = bow_scratch(docs)
    assert vocab == cv.get_feature_names_out().tolist(), "same vocabulary as CountVectorizer."
    assert (X != cv.transform(docs)).nnz == 0, "same matrix as CountVectorizer (compare entry by entry)."
    assert X.nnz == cv.transform(docs).nnz, "store only the non-zero entries."


def test_accepts_a_series_and_does_not_modify_it():
    s = pd.Series(["Refund the card", "Login the account"], index=[7, 9])
    vocab, X = bow_scratch(s)
    assert X.shape == (2, len(vocab)) and list(s) == ["Refund the card", "Login the account"], "a Series input must work (use list(...) of its values), the matrix must have one row per text and one column per vocabulary word, and the input must not be modified."
