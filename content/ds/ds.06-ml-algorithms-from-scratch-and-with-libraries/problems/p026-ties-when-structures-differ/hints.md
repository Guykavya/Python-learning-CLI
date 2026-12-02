## Hint 1

The parent has 3 zeros and 3 ones: Gini 0.5. For feature 0 the labels in order of the values are `0 0 1 0 1 1`. For feature 1 the values
1..6 belong to rows 0, 3, 5, 1, 2, 4, so the labels in order are `0 0 1 0 1 1` too.

## Hint 2

Cut after two rows: left `0 0` (Gini 0), right `1 0 1 1` (Gini 0.375): gain `0.5 − 4·0.375/6 = 0.25`. Cutting after four rows (`0 0 1 0`
against `1 1`) gives the same 0.25, but `best_for` keeps the **first** best (strict `>`). Which rows hold the two smallest values of `x1`?
