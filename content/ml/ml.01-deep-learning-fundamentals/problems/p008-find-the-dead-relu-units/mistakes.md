- **Counting zero entries** (`np.mean(H == 0)`): a healthy ReLU layer is zero on about half its entries, so this reports ~0.5
  for a layer with no dead units at all.
- **The wrong axis** (`np.all(H == 0, axis=1)`): that asks which *examples* produced no output, not which units.
- **`np.any` instead of `np.all`**: "zero on some example" is normal behaviour for ReLU.
- **Returning the count** (3) instead of the fraction (0.5).
