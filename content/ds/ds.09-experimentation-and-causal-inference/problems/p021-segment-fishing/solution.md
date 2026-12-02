## Walk-through

- Uncorrected: six segments below 0.05.
- Holm (family-wise error rate): only `s1` (`0.001 ≤ 0.005`); the next, `0.008`, exceeds `0.05/9 = 0.0056` and the procedure stops.
- BH (false discovery rate): ranks 1 to 4 pass (`0.001 ≤ 0.005`, `0.008 ≤ 0.010`, `0.012 ≤ 0.015`, `0.019 ≤ 0.020`), rank 5 does not (`0.030 > 0.025`): four discoveries.
- With 10 independent null segments the chance of at least one uncorrected "win" is 40%.

## The lesson

The same data support six, four or one "wins" depending on the question asked: *any false claim* (Holm) or *what share of my claims is false* (BH). Segments chosen **before** the experiment can be corrected over a small family; everything else is **exploratory**, labelled as such, and confirmed by a follow-up experiment.
