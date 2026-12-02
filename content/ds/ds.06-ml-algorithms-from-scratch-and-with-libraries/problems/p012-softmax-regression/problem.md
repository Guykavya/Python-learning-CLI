# Softmax regression

Chapter section 3.5. With `K` classes each class gets its own weight vector; the `K` scores of a row become probabilities with the
**softmax** `p_k = e^(z_k) / Σ_j e^(z_j)`. scikit-learn's `LogisticRegression` minimises

```text
½ Σ_k ‖w_k‖²  +  C · Σ_i (− log p_{i, y_i})          (intercepts not penalised)
```

and the gradient for the weight matrix `W` (shape `(d + 1, K)`, first row = intercepts) is `C · X̃ᵀ(P − Y) + (0; W[1:])`, with `Y` one-hot.

Write three functions:

1. `softmax(Z)`: row-wise softmax of a 2-D array. Subtract each row's maximum first, so scores like 1000 do not overflow.
2. `softmax_fit(X, y, C=1.0, lr=0.004, epochs=30000)` returns `(W, classes)`. `classes = np.unique(y)` (labels may be strings); start at
   `W = 0`; run `epochs` gradient steps `W ← W − lr · gradient`.
3. `softmax_predict_proba(W, X)` returns the `(n, K)` probabilities.

The tests run it on the standardised iris data and compare the probabilities with `LogisticRegression(C=1, tol=1e-12, max_iter=10000)` to
1e-3 (the chapter reached 8e-8 with the same settings), check accuracy, string labels and overflow.

## Example

```text
softmax(np.array([[1.0, 1.0, 1.0], [1000.0, 0.0, 0.0]]))  ->  [[1/3, 1/3, 1/3], [1.0, 0.0, 0.0]]
```
