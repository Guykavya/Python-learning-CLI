- **Mean instead of sum.** Each copy contributes its full gradient; averaging divides the bias gradient by the batch size (the bug of
  p021, hidden in a helper). Symptom: "the values are wrong. Each input entry must receive the SUM".
- **Only removing the leading axes.** `(4, 3) → (1, 3)` or `(4, 3) → (4, 1)` keeps the wrong size. Symptom: "returned shape (4, 3)".
- **Summing without `keepdims`.** `(4, 3) → (1, 3)` comes back as `(3,)`. Adding that to a `(1, 3)` gradient would broadcast silently
  in the engine; the shape check catches it.
- **Summing the trailing axes when dimensions are missing.** Broadcasting adds axes on the **left**, so `(4, 3) → (3,)` sums axis 0, not 1.
