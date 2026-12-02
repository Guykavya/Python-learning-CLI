## Hint 1

`fit_transform(docs)` gives the matrix, `transform([query])` the query vector. If every row has length 1, what does `X @ q.T` give? How do you sort descending but keep ties in index order?

## Hint 2

```text
vec = TfidfVectorizer();  X = vec.fit_transform(docs);  q = vec.transform([query])
sims = (X @ q.T).toarray().ravel()
order = argsort(-sims, kind="stable");  return [int(i) for i in order[:k] if sims[i] > 0]
```
