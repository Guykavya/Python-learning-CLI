## Hint 1

For one sentence and one position `i`, which positions `j` are "within `window`"? Mind both ends of the sentence. How do you turn a word
into a row index of `C`?

## Hint 2

For PPMI, compute the row and column probabilities as column and row vectors and multiply them (outer product) to get `P(i) P(j)` for
every cell. Where `C` is 0 the division gives `log(0) = -inf` (or `nan`): replace non-finite values by 0 before taking `max(., 0)`.
For cosine similarity, divide every row by its length, then one matrix-vector product gives all similarities.

## Hint 3

```text
cooccurrence: for each sentence t: for i: for j in range(max(0, i - window), min(len(t), i + window + 1)): if j != i: C[w_i, w_j] += 1
ppmi:         pmi = log((C / total) / (pw @ pc)); set non-finite to 0; return maximum(pmi, 0)
nearest:      unit = M / norms; sims = unit @ unit[i]; sort other indices by (-sims[j], j); take k
```
