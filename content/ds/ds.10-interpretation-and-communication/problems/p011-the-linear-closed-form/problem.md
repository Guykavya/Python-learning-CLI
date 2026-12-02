# The linear closed form

Chapter section 6.4. For a linear function `f(x) = b + Σ w_j x_j` the marginal contribution of feature `j` never depends on the other features, so its Shapley value is simply

`φ_j = w_j · (x_j − mean of x_j over the background)`.

Write `linear_shap(w, x, background_mean)` returning the array of `φ_j`. The tests check it against the exact enumeration (their own, not yours) on the **log-odds** of a fitted logistic regression: attributions are additive on the log-odds scale, not on the probability scale.

For a logistic regression trained on **raw** columns, `w` is `model.coef_[0]`.

## Example

```text
w = [2, −1, 0.5], x = [3, 1, 4], background mean [1, 1, 2]  ->  φ = [4, 0, 1]
```
