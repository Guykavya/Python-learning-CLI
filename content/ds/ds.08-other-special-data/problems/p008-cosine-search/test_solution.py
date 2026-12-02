import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from solution import search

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

DOCS = ["refund my card payment", "reset my password", "refund for the payment please", "package delayed at the warehouse", "payment card expired refund"]


def test_small_example():
    assert search("refund payment", DOCS[:3], 2) == [0, 2], "rank by the cosine similarity of TF-IDF vectors; document 1 shares no word with the query."
    assert search("zzz qqq", DOCS, 3) == [], "a query without any known word matches nothing."


def test_an_exact_duplicate_ranks_first():
    docs = make_tickets(300, seed=4)["text"].tolist()
    for i in (5, 77, 250):
        assert search(docs[i], docs, 3)[0] == i, f"a document used as the query must come first (its cosine with itself is 1); document {i} did not."


def test_zero_similarity_documents_are_not_returned_and_ties_go_to_the_smaller_index():
    docs = ["alpha beta", "gamma delta", "alpha beta", "epsilon zeta"]
    assert search("alpha", docs, 10) == [0, 2], "only documents with similarity > 0; the two identical documents tie: smaller index first."


def test_the_query_does_not_change_the_idf():
    docs = make_tickets(200, seed=5)["text"].tolist()
    query = "refund the charge zzzunknown on my card qqqunknown"
    vec = TfidfVectorizer().fit(docs)
    sims = (vec.transform(docs) @ vec.transform([query]).T).toarray().ravel()
    expected = [int(i) for i in np.argsort(-sims, kind="stable")[:5] if sims[i] > 0]
    assert search(query, docs, 5) == expected, "fit the vectoriser on the documents only; unknown query words are ignored by transform."


def test_a_billing_query_finds_billing_tickets():
    df = make_tickets(600, seed=0)
    top = search("refund for the charge on my card", df["text"].tolist(), 3)
    assert len(top) == 3 and all(df["label"].iloc[i] == "billing" for i in top), "the three closest tickets to a billing query should be billing tickets."
