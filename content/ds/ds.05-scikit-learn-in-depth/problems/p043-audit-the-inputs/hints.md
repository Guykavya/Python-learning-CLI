## Hint 1

Three questions about two lists of column names: what is in the first only, in the second only, in both but of a different kind?

## Hint 2

```text
train_cols = list(model.feature_names_in_)
missing    = [c in train_cols if c not in X_new.columns]
unexpected = [c in X_new.columns if c not in train_cols]
wrong      = [c in train_cols if c in X_new.columns and kind(X_new[c]) != train_kinds[c]]
```
