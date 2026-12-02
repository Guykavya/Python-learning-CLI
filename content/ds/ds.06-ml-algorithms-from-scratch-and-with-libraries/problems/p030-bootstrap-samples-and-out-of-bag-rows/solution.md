## Walk-through

- Row 3 is drawn three times, row 0 twice, rows 1, 5, 7 once: counts `[2, 1, 0, 3, 0, 1, 0, 1]`.
- Rows 2, 4, 6 are never drawn: they are out of bag, `3/8 = 0.375`.
- A given row is missed by one draw with probability `1 − 1/n` and by all `n` independent draws with probability `(1 − 1/n)ⁿ`:
  `(7/8)⁸ = 0.344` for `n = 8`.
- As `n` grows, `(1 − 1/n)ⁿ → e⁻¹ = 0.368`: about **36.8%** of the rows are out of bag for each tree, about 63.2% are in bag.

## The lesson

Each tree sees about two thirds of the distinct rows. Predicting each row only with the trees that did not see it gives the **out-of-bag
score**, an estimate of test accuracy that costs nothing extra (chapter section 7.2: OOB 0.960 against test 0.942 on 171 test rows).
