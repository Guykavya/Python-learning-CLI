from sklearn.dummy import DummyClassifier
from sklearn.pipeline import make_pipeline


def ticket_classifier():
    return make_pipeline(DummyClassifier(strategy="most_frequent"))
