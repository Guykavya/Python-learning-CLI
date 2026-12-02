import re

import numpy as np
import pytest
from sklearn.pipeline import Pipeline

from solution import strip_signature, train_classifier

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

def make_shortcut_data():
    dev = make_tickets(n=2400, seed=11, agent_shortcut=0.9)      # 90%: the category's usual agent handled it
    new = make_tickets(n=1200, seed=12, agent_shortcut=0.25)     # agents unrelated to the category
    return dev, new


@pytest.fixture(scope="module")
def data():
    return make_shortcut_data()


@pytest.fixture(scope="module")
def model(data):
    dev, _ = data
    return train_classifier(dev["text"], dev["label"])


def test_strip_signature():
    assert strip_signature("Card refund please. Handled by agent_asha") == "Card refund please.", "remove the signature and the whitespace before it."
    assert strip_signature("login code otp blocked.") == "login code otp blocked.", "no signature: unchanged."
    assert strip_signature("Crash again. HANDLED BY AGENT_Dev  ") == "Crash again.", "any capitalisation; strip the ends."


def test_the_vocabulary_has_no_agent_tokens(model):
    assert isinstance(model, Pipeline) and hasattr(model[0], "vocabulary_"), "return a FITTED Pipeline (vectoriser first)."
    bad = [w for w in model[0].get_feature_names_out() if "agent" in w or w in ("handled", "asha", "ben", "chen", "dev")]
    assert bad == [], f"signature tokens are still features: {bad}. Remove the signature inside the vectoriser's preprocessor."


def test_the_agent_name_no_longer_matters(model, data):
    _, new = data
    base = [re.sub(r" Handled by agent_\w+", "", t) for t in new["text"].iloc[:200]]
    a = model.predict([t + " Handled by agent_asha" for t in base])
    b = model.predict([t + " Handled by agent_dev" for t in base])
    assert np.array_equal(a, b), "the same ticket with a different agent name must get the same prediction: the cleaning must run inside the pipeline, at predict time too."


def test_accuracy_on_the_new_period(model, data):
    _, new = data
    acc = model.score(new["text"], new["label"])
    assert acc >= 0.91, f"accuracy {acc:.3f} on tickets with randomly assigned agents; the shortcut model gets about 0.88, a model without the shortcut about 0.935."
