## Hint 1

Take the five classes one at a time and run the four `if` tests of `audit` for each. Most tests pass for most classes.

## Hint 2

`Scale`: `cls(k=3)` stores `k = 6`, so `get_params()["k"]` is 6, not 3. `Refit`: `fit` stores `mean_ = 1.5`; `transform` of `[[10.0]]` stores `mean_ = 10.0`.
