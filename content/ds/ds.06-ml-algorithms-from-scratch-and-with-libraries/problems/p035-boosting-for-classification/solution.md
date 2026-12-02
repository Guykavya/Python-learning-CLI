## Approach

The tree only decides **which rows belong together**; the leaf values are then re-estimated with one Newton step on the log loss, using the
curvature `p(1 − p)`. That is what scikit-learn's `GradientBoostingClassifier` does, and why its training decision function matches to the
last digit.

## Code

See `reference.py` of this problem: `fit` keeps `(tree, {leaf: value})` per stage; `decision_function` replays them with `tree.apply`.

## Cost

As regression boosting, plus one pass over the leaves per stage.

## Another way

`HistGradientBoostingClassifier` uses the same gradient-and-Hessian idea inside the split search itself (it scores splits with `G² / H`, like
XGBoost), on binned features, which is much faster on large data.
