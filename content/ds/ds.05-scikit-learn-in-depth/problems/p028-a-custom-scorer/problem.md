# A custom scorer

Chapter section 8.2. The business question for used cars is not "what is the MAE" but "**how often is the estimate within 10 percent of the real price?**". scikit-learn lets you turn any metric into a *scorer* that `cross_val_score` and `GridSearchCV` understand.

Write two things:

- `within_10pct(y_true, y_pred)`: the **share** (between 0 and 1) of rows where `abs(y_pred - y_true) <= 0.10 * abs(y_true)`.
- `within_10pct_scorer()`: returns `make_scorer(within_10pct, ...)` configured so that **a higher value is better**.

## Example

```text
within_10pct([100, 200, 50], [105, 230, 51])   ->   0.6667      # 100:5% yes, 200:15% no, 50:2% yes
```
