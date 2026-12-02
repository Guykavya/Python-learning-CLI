import numpy as np
import pytest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline

from solution import negation_features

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


def test_the_rule_on_examples():
    assert negation_features("It was not good, but cheap.") == "it was not not_good but cheap", "the word after 'not' gets the prefix; punctuation is dropped."
    assert negation_features("never very good", scope=2) == "never not_very not_good", "scope = how many words are marked."
    assert negation_features("not good. Very good") == "not not_good very good", "the scope ends at punctuation (and by default after one word)."
    assert negation_features("") == "" and negation_features("fine product") == "fine product", "text without a negation is just lower-cased and cleaned."


def test_scope_stops_at_punctuation_and_negators_chain():
    assert negation_features("not, good") == "not good", "a comma ends the scope before the next word."
    assert negation_features("not good good", scope=5) == "not not_good not_good", "scope 5 marks the following words until the text ends."
    assert negation_features("not not bad") == "not not_not not_bad", "a negator inside a scope is marked too and starts a new scope."


def test_negated_reviews_are_now_classified_correctly():
    df = make_reviews(1500, seed=0)
    dev, test = train_test_split(df, test_size=0.3, random_state=0, stratify=df["positive"])
    plain = make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000)).fit(dev["text"], dev["positive"])
    marked = make_pipeline(TfidfVectorizer(preprocessor=negation_features), LogisticRegression(max_iter=2000)).fit(dev["text"], dev["positive"])
    has_not = test["text"].str.contains(r"\bnot\b").to_numpy()
    acc = lambda m, mask: float((m.predict(test["text"][mask]) == test["positive"][mask]).mean())
    all_rows = np.ones(len(test), dtype=bool)
    assert acc(plain, has_not) < 0.5, "(sanity) the unigram model misreads negated reviews."
    assert acc(marked, has_not) > 0.90, f"accuracy on reviews with 'not': {acc(marked, has_not):.3f}; mark the word after 'not' so that 'not_bad' and 'bad' are different features."
    assert acc(marked, all_rows) > acc(plain, all_rows) + 0.15, "the overall accuracy must improve clearly, and the reviews without negation must not get worse."
    assert acc(marked, ~has_not) >= acc(plain, ~has_not) - 0.02, "the reviews without negation must not get worse (by more than 0.02) when you mark the words after not."
