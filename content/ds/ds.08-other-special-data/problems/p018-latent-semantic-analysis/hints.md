## Hint 1

`TruncatedSVD` works on sparse matrices (PCA does not). Its `fit_transform` returns the documents in the space of the first `k` components. Why do you then scale each row to length 1 before comparing documents?

## Hint 2

```text
Z = TruncatedSVD(n_components=k, random_state=seed).fit_transform(X)
norms = row lengths of Z, with 0 replaced by 1
return Z / norms
```
