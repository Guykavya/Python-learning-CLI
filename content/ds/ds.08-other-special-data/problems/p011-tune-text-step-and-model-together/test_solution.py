import numpy as np
import pytest
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold, cross_val_score
from sklearn.pipeline import make_pipeline

from solution import tune_text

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

DF = make_tickets(400, seed=0)


@pytest.fixture(scope="module")
def gs():
    return tune_text(DF["text"], DF["label"])


def test_the_grid_the_folds_and_the_refit(gs):
    assert isinstance(gs, GridSearchCV) and hasattr(gs, "best_estimator_"), "return the FITTED GridSearchCV (with refit=True)."
    assert len(gs.cv_results_["params"]) == 8, "2 values of ngram_range times 4 values of C = 8 candidates."
    assert gs.n_splits_ == 3 and gs.scoring == "accuracy", "use cv=3 folds and accuracy scoring in GridSearchCV."
    keys = set().union(*[set(p) for p in gs.cv_results_["params"]])
    assert keys == {"tfidf__ngram_range", "clf__C"}, "name the pipeline steps tfidf and clf so the grid keys are tfidf__ngram_range and clf__C."
    assert set(gs.cv_results_["param_tfidf__ngram_range"]) == {(1, 1), (1, 2)}, "the ngram_range grid must try exactly (1, 1) and (1, 2)."


def test_the_best_pipeline_reads_raw_text(gs):
    assert gs.best_estimator_.predict(["Refund my card, the invoice charge is wrong."])[0] == "billing", "the best estimator is a whole pipeline (refit=True), so it must accept raw text and predict billing for the refund text."
    assert list(gs.best_estimator_.named_steps) == ["tfidf", "clf"], "the best pipeline must keep its two named steps, tfidf then clf, in that order."


def test_the_vocabulary_comes_from_the_training_texts_only(gs):
    ngram = gs.best_params_["tfidf__ngram_range"]
    expected = len(CountVectorizer(ngram_range=ngram).fit(DF["text"]).vocabulary_)
    assert len(gs.best_estimator_.named_steps["tfidf"].vocabulary_) == expected, "the refitted vectoriser is fitted on X, nothing else."


def test_not_worse_than_the_untuned_default(gs):
    cv = StratifiedKFold(3, shuffle=True, random_state=0)
    default = cross_val_score(make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000)), DF["text"], DF["label"], cv=cv).mean()
    assert gs.best_score_ >= default - 1e-9, "the best of 8 candidates that include the defaults cannot be worse than the default pipeline on the same folds."
