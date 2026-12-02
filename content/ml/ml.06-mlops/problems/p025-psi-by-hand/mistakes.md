- **Using the unclipped `0.00` in the logarithm**: `ln(0)` does not exist; the program clips to `0.0001` first.
- **Printing the clipped share** in the `cur` column: the print uses the original list `cur`, so it shows `0.00`.
- **A negative term**: both factors always have the same sign; if you got a negative number, check the sign of one `ln`.
- **Forgetting the verdict thresholds**: `0.2408` is `moderate` (at least 0.1, below 0.25), `4.6348` is `major`.
- **Rounding terms first, then adding**: the printed total is the rounded sum of the exact terms (here both ways give the same digits,
  but do not rely on it).
- **Expecting a different value for `swapped`**: PSI is symmetric.
