# BM25 from scratch

Chapter section 3.1. BM25 scores a document by the query terms it contains, weighting **rare** terms more (IDF), damping **repeats** (`k1`) and **long** documents (`b`). Write `BM25(texts, k1=1.5, b=0.75)` (the chapter's `tokenize` is given in `starter.py`):

- documents are `tokenize(text)` lists; `n` documents, `avg_len` = mean document length (in tokens);
- for each term, `df` = number of documents containing it, and `idf = log(1 + (n − df + 0.5) / (df + 0.5))` (natural log);
- `scores(query)` returns a list of `n` floats: for each **distinct** query term `w` and each document `i` containing it `tf` times,
  `score[i] += idf(w) · tf · (k1 + 1) / (tf + k1 · (1 − b + b · len_i / avg_len))`;
- `search(query, k=10)` returns up to `k` pairs `(document index, score)`, best first, **ties broken by the lower index**, and **only scores above 0**.

## Example

```text
texts = ["red apple", "green apple", "red car"]      idf(red) = idf(apple) = log(1.6) = 0.4700, idf(green) = idf(car) = log(8/3) = 0.9808
scores("red apple") = [0.9400, 0.4700, 0.4700]        search("green car") = [(1, 0.9808), (2, 0.9808)]
```
