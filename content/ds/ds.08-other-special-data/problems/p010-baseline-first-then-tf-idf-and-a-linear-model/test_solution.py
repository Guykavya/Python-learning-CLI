import numpy as np
import pytest
from sklearn.dummy import DummyClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_score
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.utils.validation import check_is_fitted

from solution import ticket_classifier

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


@pytest.fixture(scope="module")
def tickets():
    return make_tickets(1200, seed=0)


def test_an_unfitted_pipeline_with_the_vectoriser_inside():
    pipe = ticket_classifier()
    assert isinstance(pipe, Pipeline), "return a Pipeline, so that cross-validation refits the vectoriser on every training fold."
    with pytest.raises(Exception):
        check_is_fitted(pipe[-1])
    assert hasattr(pipe[0], "get_feature_names_out") and hasattr(pipe[-1], "predict"), "step 1 is a text vectoriser, the last step a classifier."


def test_it_reads_raw_text_and_learns_the_classes(tickets):
    pipe = ticket_classifier().fit(tickets["text"], tickets["label"])
    assert list(pipe.classes_) == ["billing", "bug", "login", "shipping"], "the pipeline must learn the four ticket classes, sorted: billing, bug, login, shipping."
    assert pipe.predict(["Refund my card, the invoice charge is wrong."])[0] == "billing", "a text about a refund and an invoice charge must be predicted as billing: is the vectoriser the first step so raw text goes in?"
    assert pipe.predict(["Package delayed at the warehouse, courier tracking shows nothing."])[0] == "shipping", "a text about a delayed package and courier tracking must be predicted as shipping."


def test_cross_validated_macro_f1_clearly_beats_the_baseline(tickets):
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    ours = cross_val_score(ticket_classifier(), tickets["text"], tickets["label"], cv=cv, scoring="f1_macro").mean()
    dummy = cross_val_score(make_pipeline(DummyClassifier(strategy="most_frequent")), tickets["text"], tickets["label"], cv=cv, scoring="f1_macro").mean()
    assert dummy < 0.2, "(sanity) the majority-class baseline is near 0.1 macro-F1 on four balanced classes."
    assert ours >= 0.88, f"macro-F1 {ours:.3f}: TF-IDF features with a linear model should reach about 0.93 on these tickets."
