# Trace TF-IDF by hand

Chapter section 4.1. TF-IDF rescales each word count by how rare the word is in the collection, then scales each document row to length 1:

```text
idf(t)     = ln((1 + N) / (1 + df(t))) + 1        N = number of documents, df = number of documents containing t
tfidf(t,d) = count(t, d) · idf(t),   then the row is divided by its Euclidean length
```

Hand-trace the program and write **every line it prints**, in order, in `answer.txt` (three decimals, as printed). Useful: `ln(4/3) = 0.2877`, `ln(1) = 0`, `√7.6325 = 2.7627`.

```python
import math

docs = [["red", "red", "blue"], ["blue", "green", "green"], ["blue", "red", "green"]]
vocab = sorted({w for d in docs for w in d})
N = len(docs)
df = {w: sum(w in d for d in docs) for w in vocab}
idf = {w: math.log((1 + N) / (1 + df[w])) + 1 for w in vocab}
for w in vocab:
    print(f"idf {w}: {idf[w]:.3f}")
row = [docs[0].count(w) * idf[w] for w in vocab]
norm = math.sqrt(sum(v * v for v in row))
print("vocabulary:", vocab)
print("row 1:", [round(v / norm, 3) for v in row])
```

## Example

With `N = 3` and a word in all three documents: `idf = ln(4/4) + 1 = 1.000`. A word in 1 document: `ln(4/2) + 1 = 1.693`.

## After you answer

`blue` appears in every document and still has a weight above 0. Which part of the formula makes sure of that, and what would a plain `ln(N/df)` give?
