import numpy as np
import pytest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from solution import explain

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
    return make_pipeline(TfidfVectorizer(ngram_range=(1, 2)), LogisticRegression(max_iter=2000)).fit(df["text"], df["label"])


@pytest.fixture(scope="module")
def review_model():
    df = make_reviews(1500, seed=0)
    return make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000)).fit(df["text"], df["positive"])


TICKETS = ["Again can not emaail locked hi since for can refund with toay you to bloked.", "Refund my card payment", "Package delayed at the warehouse again", "Screen freezes after the update, crash and error"]


@pytest.mark.parametrize("i", range(4))
def test_contributions_add_up_to_the_decision_score_multiclass(ticket_model, i):
    e = explain(ticket_model, TICKETS[i], k=4)
    pred = ticket_model.predict([TICKETS[i]])[0]
    scores = ticket_model.decision_function([TICKETS[i]])[0]
    assert e["predicted"] == pred, "predicted = the model's own prediction."
    assert abs(e["score"] - scores[list(ticket_model.classes_).index(pred)]) < 1e-9, "score = the decision-function value of the predicted class."
    assert abs(e["intercept"] + sum(e["contributions"].values()) - e["score"]) < 1e-9, "intercept + sum of the contributions must equal the score exactly."


@pytest.mark.parametrize("text", ["the item was not bad", "really great battery love it", "awful useless screen"])
def test_binary_model_uses_two_rows(review_model, text):
    e = explain(review_model, text)
    d = review_model.decision_function([text])[0]
    expected = d if e["predicted"] == review_model.classes_[1] else -d
    assert e["predicted"] == review_model.predict([text])[0], f"the predicted class must be the one the model predicts for {text!r}."
    assert abs(e["score"] - expected) < 1e-9, "binary: the score of class 1 is the decision function, the score of class 0 is minus it."
    assert abs(e["intercept"] + sum(e["contributions"].values()) - e["score"]) < 1e-9, "the intercept plus all word contributions must add up to the score: contributions are coefficient * feature value."


def test_top_is_sorted_and_only_present_words_count(ticket_model):
    text = "Refund my card payment refund"
    e = explain(ticket_model, text, k=3)
    contributions = e["contributions"]
    assert len(e["top"]) == 3 and [w for w, _ in e["top"]] == sorted(contributions, key=lambda w: -contributions[w])[:3], "top = the k largest contributions, largest first."
    assert all(abs(contributions[w] - c) < 1e-12 for w, c in e["top"]), "each (word, value) pair in top must carry the same value as in contributions."
    assert "warehouse" not in contributions and all(isinstance(w, str) for w in contributions), "only words that occur in the text have a contribution (the others have tf-idf 0)."
    assert "refund" in contributions and e["top"][0][1] == max(contributions.values()), "the strongest contribution (largest value) must come first in top, and the repeated word refund must appear in contributions."


def test_unknown_text_has_no_contributions(ticket_model):
    e = explain(ticket_model, "zzz qqq")
    assert e["contributions"] == {} and e["top"] == [] and abs(e["score"] - e["intercept"]) < 1e-12, "a text with no known word is explained by the intercept alone."
