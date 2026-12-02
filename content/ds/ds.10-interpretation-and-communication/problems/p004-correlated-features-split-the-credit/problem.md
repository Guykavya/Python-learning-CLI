# Correlated features split the credit

Chapter section 4.3. `income` and `income_k` carry the same information (the second is a noisy copy of the first). Shuffle one of them and the model falls back on the other, so **each looks unimportant although the pair is crucial**. The remedy: shuffle the correlated columns **together**, as a group.

Write `grouped_permutation_importance(model, X, y, groups, n_repeats=10, seed=0)`:

- `groups` is a `dict {group name: [column names]}`; a group of one column is the ordinary permutation importance;
- the baseline is `roc_auc_score(y, model.predict_proba(X)[:, 1])`;
- create **one** generator `rng = np.random.default_rng(seed)` and use it for all groups, in the order of the dict;
- for every group and repeat: draw `perm = rng.permutation(len(X))`, copy `X`, replace **all the group's columns together** by `X[cols].to_numpy()[perm]` (the same row order for every column of the group, which keeps their mutual relationship), and record `baseline − AUC` of the shuffled copy;
- return a `DataFrame` whose index holds the group names and whose columns are `"mean AUC drop"` and `"std"` (`np.std` with the default `ddof=0`) over the repeats.

Never modify the `X` you were given.

## Example

```text
groups = {"a": ["a"], "b": ["b"], "a + b": ["a", "b"]}
          mean AUC drop   std
a                0.0xx  0.00x       <- the copy b covers for a ...
b                0.0xx  0.00x
a + b            0.2xx  0.01x       <- ... but not when both are shuffled together
```
