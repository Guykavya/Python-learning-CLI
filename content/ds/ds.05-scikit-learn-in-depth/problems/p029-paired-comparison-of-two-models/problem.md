# Paired comparison of two models

Chapter section 8. Two models scored on the **same folds** have a score per fold each. The fold-by-fold differences cancel the part of the noise that comes from easy and hard folds. Write `paired_fold_diff(a_scores, b_scores)` for two lists of fold scores (**higher is better**) that returns a dict:

```text
{"mean": mean of d, "std": sample standard deviation of d (n - 1), "t": mean / (std / sqrt(n))}      where d = a - b, fold by fold
```

If `std` is exactly 0: `t` is `0.0` when `mean` is 0, otherwise `inf` or `-inf` with the sign of `mean`. A large positive `t` (say above 2) means `a` is better than `b` by more than the noise.

## Example

```text
paired_fold_diff([0.78, 0.74, 0.80], [0.74, 0.73, 0.78])
   d = [0.04, 0.01, 0.02]  ->  {"mean": 0.0233, "std": 0.0153, "t": 2.646}
```
