# Pick a scaler

Chapter section 3. Write `scale(X_train, X_test, kind)` that scales two NumPy arrays with one of three scalers:

| `kind` | scaler |
|---|---|
| `"standard"` | `StandardScaler` (mean 0, standard deviation 1) |
| `"minmax"` | `MinMaxScaler` (training min to 0, max to 1) |
| `"robust"` | `RobustScaler` (median and interquartile range, good against outliers) |

Learn the scaling numbers from `X_train` **only**, then apply them to both arrays. Return `(train_scaled, test_scaled)`. For any other `kind`, raise `ValueError`.

## Example

```text
scale(np.array([[1.], [3.]]), np.array([[5.]]), "minmax")   ->   (array([[0.], [1.]]), array([[2.]]))
```

The test value 5 lies outside the training range, so it becomes 2.0: scalers do not clip.
