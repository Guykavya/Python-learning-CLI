## Walk-through

- `df`: blue 3, green 2, red 2 → `idf(blue) = ln(4/4) + 1 = 1.000`, `idf(green) = idf(red) = ln(4/3) + 1 = 1.288`.
- Row 1 (counts `[1, 0, 2]`) → `[1.000, 0, 2.575]`, length `2.763` → `[0.362, 0.0, 0.932]`.

## The lesson

The rarer words get larger weights, and the L2 normalisation makes every row length 1, so the dot product of two rows is their **cosine similarity**. The final `+ 1` of scikit-learn's smoothed idf keeps a word that is in every document from getting weight 0 (a plain
`ln(N/df)` gives exactly 0 for `blue`, which would erase it); the `1 + ` inside the fraction avoids dividing by zero for a word in no document.
