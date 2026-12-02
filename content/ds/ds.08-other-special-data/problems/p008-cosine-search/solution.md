## Approach

Cosine similarity ignores length and rewards shared **rare** words, which is what TF-IDF weights up. The discipline is the same as in a model: the vectoriser learns from the collection only, and the query is applied with `transform`.

## Code

```python
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer


def search(query, docs, k):
    vec = TfidfVectorizer()
    X = vec.fit_transform(list(docs))
    q = vec.transform([query])
    sims = (X @ q.T).toarray().ravel()
    order = np.argsort(-sims, kind="stable")
    return [int(i) for i in order[:k] if sims[i] > 0]
```

## Cost

One sparse product per query; the matrix is built once in a real engine (here once per call).

## Another way

For a big collection, fit once and keep `vec` and `X`; for a very big one, use an inverted index or an approximate nearest-neighbour library. For typos, character n-grams (`analyzer="char_wb"`) make `passwrod` find `password`.
