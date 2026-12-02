- **Transposes in the wrong place** (`out.grad @ o.data` or `out.grad.T @ self.data`). Shapes break, or come out right only for square
  matrices. Symptom: "grad of A (3, 4) has shape ...".
- **`=` instead of `+=`.** A weight used twice (`(X @ W) @ W`) keeps only one contribution. Symptom: "W is used in two matrix products".
- **Forgetting the `/ N`** in the cross-entropy backward. Every gradient is `N` times too large. Symptom: "dW0 differs from the
  hand-written backprop".
- **`log(softmax(x))` instead of `log_softmax`.** Logits of 1000 overflow to `inf`/`nan`. Symptom: "logits of 1000 must not overflow".
- **`sum` returning a NumPy float** instead of a `Tensor`. Then `.backward()` does not exist on the result.
- **Forgetting `_prev`.** `Tensor(x @ w)` without `(self, o)` cuts the graph; the weights get no gradient at all.
