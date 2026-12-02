- **Dividing by the number of bins** or by a common length: each share is a count divided by **its own** sample size.
- **No `eps`**: an empty bin gives `inf` or `nan`, which breaks every dashboard that reads the number.
- **Edges from the current window**: the bins must come from the reference, or a shift in the data moves the bins with it and hides itself.
- **Finite outer edges** (`min` and `max` of the reference): values outside the reference range vanish from the histogram. Use `-inf`
  and `+inf` for the outer edges.
- **Forgetting `float(...)`** at the end: a NumPy scalar prints as `np.float64(0.1013...)` and is awkward in JSON.
- **`abs(q - p) * ...`** or other "fixes" for negative terms: the terms are already non-negative.
