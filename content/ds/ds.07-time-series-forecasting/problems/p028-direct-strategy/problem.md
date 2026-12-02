# Direct strategy

Chapter sections 9.2 and 9.3. To forecast `h` steps ahead you can train **one model per horizon `k`**: model `k` learns to predict `y[t + k]` from what is known at `t`.

Write `direct_forecast(y_train, h, make_model, n_lags=7)` returning an array of `h` forecasts (steps 1 to `h` after the last value of `y_train`):

- `y = np.asarray(y_train, dtype=float)`, `n = len(y)`.
- The features at time `t` are the last `n_lags` values **up to and including** `t`: `y[t − n_lags + 1 : t + 1]` (oldest first).
- For each `k = 1 … h`: build the training pairs for **every `t` with `t ≥ n_lags − 1` and `t + k ≤ n − 1`**: features at `t`, target `y[t + k]`. No target may lie beyond the end of `y_train`.
  Create a fresh model with `make_model()`, call `fit(X_k, target_k)`, and predict from the features of the **last** time `t = n − 1`.
- Raise `ValueError` if some model would have fewer than 2 training pairs.

`make_model` is a function that returns a new unfitted scikit-learn-style model (for example `LinearRegression`). The tests use a spy model that records its training data.

## Example

```text
y_train = 1, 2, 3, ..., 20 (a straight line), n_lags = 3, h = 2, make_model = LinearRegression
model 1 trains on pairs (y[t-2:t+1] -> y[t+1]); model 2 on pairs (y[t-2:t+1] -> y[t+2]);  forecast [21, 22]
```
