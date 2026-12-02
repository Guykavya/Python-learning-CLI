## Walk-through

- `PD(age=30)`: `f(30, 50) = 3 − 1 + 0.5 = 2.5`; `f(30, 60) = 3 − 1.2 + 0.5 = 2.3`; `f(30, 100) = 3 − 2 + 0.5 = 1.5`. Mean `(2.5 + 2.3 + 1.5) / 3 = 2.1`.
- `PD(age=40)`: every value is 1.0 higher: `3.5, 3.3, 2.5`, mean `3.1`.
- Slope: `(3.1 − 2.1) / 10 = 0.1` (the printed `round(..., 2)` of a float close to 0.1 is `0.1`).
- ICE of borrower 0 (income 50): `f(30, 50) = 2.5`, `f(40, 50) = 3.5`.
- Mean income: `(50 + 60 + 100) / 3 = 70.0`.

## The lesson

Partial dependence fixes the feature at `a` for **everybody** and averages over the other columns; the borrowers' own ages are overwritten. For an additive model the partial dependence is a straight line with the model's own slope (0.1 per year) shifted by the average of the other terms (−1.4 + 0.5 at mean income 70). ICE shows one borrower's curve (parallel to the average here, because there is no interaction); with an interaction the curves would fan out and the average would hide it.
