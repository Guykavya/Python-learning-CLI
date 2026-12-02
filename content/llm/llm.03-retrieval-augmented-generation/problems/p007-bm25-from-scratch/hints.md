## Hint 1

Do the counting once in `__init__`: the tokenised documents, the average length, and for each term the list of `(document, count)` pairs (a "posting list"). Then `scores` only walks the posting lists of the query's terms.

## Hint 2

```text
postings[word] = [(i, count), ...];  idf[word] = log(1 + (n - len(postings[word]) + 0.5) / (len(postings[word]) + 0.5))
scores: for word in set(tokenize(query)): for i, tf in postings.get(word, ()): out[i] += idf * tf * (k1+1) / (tf + k1 * (1 - b + b * len_i / avg))
search: sorted(enumerate(scores), key=-score)[:k], keep score > 0
```
