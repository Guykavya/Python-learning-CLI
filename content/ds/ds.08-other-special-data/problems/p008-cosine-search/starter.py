import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def search(query, docs, k):
    return list(range(min(k, len(docs))))
