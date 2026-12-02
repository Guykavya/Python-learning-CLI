import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


def strip_signature(text):
    return re.sub(r"handled by agent_\w+", "", text, flags=re.I).strip()


def _clean(text):
    return strip_signature(text).lower()


def train_classifier(texts, labels):
    return make_pipeline(TfidfVectorizer(preprocessor=_clean), LogisticRegression(max_iter=2000)).fit(texts, labels)
