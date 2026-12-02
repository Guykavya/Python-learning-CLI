import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def search(query, docs, k):
    vec = TfidfVectorizer()
    X = vec.fit_transform(list(docs))
    q = vec.transform([query])
    sims = (X @ q.T).toarray().ravel()
    order = np.argsort(-sims, kind="stable")
    return [int(i) for i in order[:k] if sims[i] > 0]
