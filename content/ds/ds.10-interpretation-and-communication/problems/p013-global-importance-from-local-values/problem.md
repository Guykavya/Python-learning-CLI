# Global importance from local values

Chapter section 6.7. Averaging the **absolute** Shapley values of many borrowers gives a global importance with a direct meaning: how many log-odds units this feature moves a typical prediction.

Write `shap_importance(PHI, names)`: `PHI` is a 2-D array with one row of Shapley values per borrower and one column per feature; return a `pandas.Series` named `"mean |phi|"`, indexed by feature name, with the mean of `|φ|` over the rows, **sorted from largest to smallest**.

Why the absolute value? Positive and negative contributions of the same feature cancel in a plain mean: a feature that raises the risk of half the borrowers and lowers it for the other half is important, but its mean `φ` is about 0.

## Example

```text
PHI = [[ 1, -2, 0],      names = ["a", "b", "c"]
       [-1,  2, 0.5]]
-> b 2.0, a 1.0, c 0.25
```
