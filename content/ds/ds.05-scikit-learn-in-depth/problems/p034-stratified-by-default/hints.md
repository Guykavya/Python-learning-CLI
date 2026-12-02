## Hint 1

Two conditions must hold for `StratifiedKFold`: the estimator is a classifier **and** `y` looks like class labels (binary or multiclass).

## Hint 2

Each stratified test fold takes 2 rows: one of each class. `check_cv(None)` without `y` uses the plain default splitter with 5 folds.
