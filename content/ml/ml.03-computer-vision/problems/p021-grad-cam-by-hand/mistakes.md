- **Summing the gradient instead of averaging** (`[2.0, -0.5]`): the shape of the map is the same, the numbers on lines 1-3 are 4 times
  larger.
- **Weighting by the gradient pixel by pixel** (`G * A`) instead of by one weight per channel. That is a different method
  ("gradient x activation").
- **Keeping the sign of `-0.25` after the ReLU.** ReLU keeps only the positive part: `0.0`.
- **Peak as `(0, 3)` or `3`.** `argmax` returns the flattened index 3; `divmod(3, 2)` gives row 1, column 1.
