from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline


def ticket_classifier():
    return make_pipeline(TfidfVectorizer(), LogisticRegression(max_iter=2000))
