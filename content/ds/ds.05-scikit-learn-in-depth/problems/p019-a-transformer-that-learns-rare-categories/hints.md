## Hint 1

What is the question `fit` answers? What does `transform` do with the answer? Which table do you ask the question of?

## Hint 2

```text
fit:       for each column: frequent_[col] = the set of values whose count >= min_count  (value_counts)
transform: check_is_fitted; copy; for each column: keep the value if it is in the set, else other
           (Series.where(mask, other) keeps where the mask is True)
```
