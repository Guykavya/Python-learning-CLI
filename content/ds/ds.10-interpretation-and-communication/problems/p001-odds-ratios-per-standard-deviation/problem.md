# Odds ratios per standard deviation

Chapter section 3.1. A logistic regression says `log-odds = b + Σ w_j x_j`: raising feature `j` by one **unit** multiplies the odds by `exp(w_j)`. But units differ (a year, a dollar, a ratio between 0 and 1), so raw coefficients cannot be compared. Express each effect for a **one-standard-deviation** increase instead: `exp(w_j · sd_j)`.

Write `odds_ratio_table(model, X, names)`:

- `model` is a fitted `LogisticRegression` trained on the **raw** (unscaled) columns, so `model.coef_[0][j]` belongs to column `j`;
- `X` is the table the model was trained on (a DataFrame or a 2-D array); the standard deviation of a column is `ddof=0` (what `StandardScaler` uses);
- return a `dict` `{name: odds ratio per one standard deviation}`, in the order of `names`.

A feature with a zero coefficient has an odds ratio of exactly `1.0`; a negative coefficient gives a value below 1.

## Example

```text
coef_ = [[0.5, 0.0, -2.0]], standard deviations (1.0, 3.0, 0.5)
-> {"a": exp(0.5) = 1.6487, "b": 1.0, "c": exp(-1.0) = 0.3679}
```
