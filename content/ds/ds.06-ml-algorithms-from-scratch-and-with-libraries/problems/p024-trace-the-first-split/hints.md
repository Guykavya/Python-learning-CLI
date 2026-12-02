## Hint 1

Write the labels in the order of feature 0 (it is already sorted: `0 0 1 0 0 1 1 1`) and in the order of feature 1 (values 1, 2, ..., 8
belong to rows 6, 4, 2, 8, 7, 5, 1, 3, so the labels are `1 0 0 1 1 0 0 1`).

## Hint 2

Feature 0 at 5.5: left `0 0 1 0 0` (Gini 1 − 17/25 = 0.32), right `1 1 1` (Gini 0): weighted `5 · 0.32 / 8 = 0.2`. The parent is 4 zeros and
4 ones, Gini 0.5, so the gain is 0.3.
