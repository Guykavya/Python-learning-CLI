- **`dZ.mean(0)` for the bias.** `dlogits` already carries the `1/N` of the mean loss; averaging divides by `N` again.
  Symptom: "db0: relative error ... the bias gradient is the SUM of dZ".
- **Missing activation derivative** (`dZ = dZ @ W.T`). The check fails on every layer below the top. Symptom: a `dW0` message.
- **`df(A)` instead of `df(Z)`.** For ReLU this happens to work (`A > 0` exactly when `Z > 0`), so it hides; for tanh,
  `1 − tanh(A)²` is wrong. Symptom: "dW0 ... use the activation's OUTPUT instead of Z".
- **`dZ @ W` without the transpose, or `dZ.T @ A`.** Shapes break or come out transposed. Symptom: "has shape ... but its parameter has shape".
- **Wrong order** (`[db, dW]` or not reversed). The shape check catches it for networks whose layers have different sizes.
- **`dZ *= ...` on `dlogits`.** Changes the caller's array. Symptom: "backward changed the dlogits it was given".
