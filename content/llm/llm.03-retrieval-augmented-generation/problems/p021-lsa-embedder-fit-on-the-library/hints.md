## Hint 1

Write `_tfidf(texts)` first (a helper used by both `fit` and `embed`). `fit` then needs the vocabulary and the IDF **before** it can build the matrix. Where does `embed` get the low-dimensional vectors from?

## Hint 2

```text
fit: docs = [set(tokenize(t))]; words = sorted(union); vocab = {w: i}; df = [sum(w in d for d in docs)]; idf = log((1+n)/(1+df)) + 1
     _, _, vt = np.linalg.svd(self._tfidf(texts), full_matrices=False); components = vt[:min(dim, len(vt))]
embed: normalise(self._tfidf(texts) @ components.T)
```
