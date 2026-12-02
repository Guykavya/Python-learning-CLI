## Hint 1

Write the pieces of problem 12 first (a numeric branch, a categorical branch, a `ColumnTransformer`). What is the last step of the whole chain?

## Hint 2

```text
num  = impute(median) -> scale
cat  = impute(most_frequent) -> one-hot(handle_unknown="ignore", dense)
prep = ColumnTransformer([("num", num, NUM), ("cat", cat, CAT)])      # listed_on and description: dropped
return make_pipeline(prep, Ridge())
```
