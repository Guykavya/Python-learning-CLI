import numpy as np
import pytest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from solution import top_words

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

import numpy as np
import pandas as pd
POS = "good great excellent love amazing perfect fantastic reliable smooth happy".split()
NEG = "bad terrible awful hate broken useless poor slow disappointing annoying".split()
NEUTRAL = "the a this product item it was is very really quite overall bought delivery price quality battery screen".split()

def make_reviews(n=3000, seed=0):
    r = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        positive = r.random() < 0.5
        words = list(r.choice(NEUTRAL, r.integers(3, 8)))
        for _ in range(r.integers(1, 4)):
            u = r.random()
            if u < 0.22:                                                       # negation: flips the meaning of the next word
                w = r.choice(NEG if positive else POS)
                words += ["not", w]                                            # "not bad" is positive, "not good" is negative
            elif u < 0.30:                                                     # a misleading word of the other sentiment
                words.append(r.choice(NEG if positive else POS))
            else:
                words.append(r.choice(POS if positive else NEG))
        rows.append((" ".join(words), int(positive)))
    return pd.DataFrame(rows, columns=["text", "positive"])


@pytest.fixture(scope="module")
def ticket_model():
    df = make_tickets(1200, seed=0)
    return make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000)).fit(df["text"], df["label"])


@pytest.fixture(scope="module")
def review_model():
    df = make_reviews(1500, seed=0)
    return make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000)).fit(df["text"], df["positive"])


def test_multiclass_tickets(ticket_model):
    out = top_words(ticket_model, 6)
    assert set(out) == {"billing", "bug", "login", "shipping"} and all(len(v) == 6 for v in out.values()), "one list of k words per class."
    for cls, words in out.items():
        planted = sum(w in CLASS_WORDS[cls] for w in words)
        assert planted >= 5, f"{cls}: only {planted} of the 6 top words are keywords of the class; take the LARGEST coefficients of that class's row of coef_: {words}"
    names, coef = ticket_model[0].get_feature_names_out(), ticket_model[-1].coef_
    for i, cls in enumerate(ticket_model[-1].classes_):
        assert out[cls][0] == names[int(np.argmax(coef[i]))], "the first word is the one with the largest weight, largest first."


def test_binary_reviews_use_both_signs(review_model):
    out = top_words(review_model, 5)
    assert set(out) == {0, 1}, f"a binary model must return exactly the two classes, got {sorted(out)}."
    assert all(w in POS for w in out[1]), f"positive class: its largest weights are positive words, got {out[1]}"
    assert all(w in NEG for w in out[0]), f"negative class: a binary model has ONE weight vector; the words of class 0 are the most negative weights, got {out[0]}"


def test_k_is_respected(ticket_model):
    assert all(len(v) == 3 for v in top_words(ticket_model, 3).values()), "every class must get exactly k words, not more or fewer."
