# Vectors from counting

Chapter section 2.3. Words used in similar contexts get similar vectors, and you can see it without any neural network: count which
words appear near each word, turn the counts into **positive pointwise mutual information** (PPMI), and compare the rows with cosine
similarity.

Write three functions in `solution.py` (NumPy only):

- `cooccurrence(sentences, window=1)`: `sentences` is a list of strings of space-separated words. `vocab` is the **sorted** list of
  distinct words. `C[i, j]` counts how often word `vocab[j]` appears within `window` positions of an occurrence of `vocab[i]`, **in the
  same sentence**, not counting the position itself. Return `(vocab, C)` with `C` an integer array `(n, n)`. (So `C` is symmetric.)
- `ppmi(C)`: with `total = C.sum()`, `P(i, j) = C[i, j] / total`, `P(i) = row sum / total`, `P(j) = column sum / total`, return
  `max(log(P(i, j) / (P(i) P(j))), 0)` as floats, and `0` where `C[i, j] == 0` (the log of 0 would be `-inf`).
- `nearest(word, vocab, M, k=1)`: the `k` words whose rows of `M` have the highest **cosine similarity** with the row of `word`,
  excluding `word` itself, best first; equal similarities in `vocab` order.

## Example

```python
vocab, C = cooccurrence(["a b a"], window=1)
vocab, C.tolist()            # (['a', 'b'], [[0, 2], [2, 0]])
cooccurrence(["a b a"], window=2)[1].tolist()    # [[2, 2], [2, 0]]  (the two a's are 2 apart)
ppmi(np.array([[0, 2], [2, 0]])).round(4).tolist()   # [[0.0, 0.6931], [0.6931, 0.0]]   (log 2)
```

On the six sentences below (window 1) the nearest neighbour of `cat` is `dog`, of `king` is `queen`, and of `fish` is `meat`. Before
you run anything, look at the words right next to `cat` and next to `dog`: why must their rows be identical?

```text
the cat drinks milk      the dog drinks milk      my cat eats fish
my dog eats meat         the king rules the land  the queen rules the land
```
