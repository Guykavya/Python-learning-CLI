## Hint 1

Put the two arms in one array to find the cap (`np.r_[a, b]`), then apply `np.minimum(values, cap)` to each arm separately. Why is it important that the cap is the same for both arms?

## Hint 2

```text
cap = np.quantile(np.r_[y_c, y_t], q)
result = welch(np.minimum(y_c, cap), np.minimum(y_t, cap), alpha);  result["cap"] = cap
```
