# Cost-complexity pruning

Chapter section 6.6. Instead of stopping a tree early, grow it fully and **prune** branches whose gain does not pay for their size. The price
per leaf is `ccp_alpha`: the pruned tree minimises `impurity + ccp_alpha × number of leaves`.

Write `best_ccp_alpha(X, y, cv)`:

1. `path = DecisionTreeClassifier(random_state=0).cost_complexity_pruning_path(X, y)` gives the increasing list `path.ccp_alphas` at which
   branches disappear. The **last** alpha prunes everything down to the root; drop it.
2. For each remaining alpha, the mean of `cross_val_score(DecisionTreeClassifier(ccp_alpha=a, random_state=0), X, y, cv=cv)`.
3. Return the alpha with the best mean CV accuracy. On a tie return the **largest** alpha (the smaller tree).

## Example

```text
alpha = 0       -> the full tree (16 leaves on the chapter's cancer split)
best alpha      -> a tree with a handful of leaves whose CV accuracy is at least as good
```
