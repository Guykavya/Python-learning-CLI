## Hint 1

For each group and each repeat you need ONE random row order, applied to all the group's columns at once: that is what keeps the columns of a row together. Why would shuffling `a` and `b` with two separate permutations be a different (and worse) experiment?

## Hint 2

```text
rng = default_rng(seed);  base = auc(y, proba(X))
for name, cols in groups: for each repeat:
    perm = rng.permutation(len(X));  Xp = X.copy();  Xp[cols] = X[cols].to_numpy()[perm]
    drops.append(base - auc(y, proba(Xp)))
```
