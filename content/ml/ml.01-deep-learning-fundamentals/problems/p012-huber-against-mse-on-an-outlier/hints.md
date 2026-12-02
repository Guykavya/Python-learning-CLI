## Hint 1

What is the derivative of `½ e²` with respect to `e`? And of `δ (|e| − ½ δ)` for `e > 0`, and for `e < 0`? What do the two
answers have in common at `|e| = δ`?

## Hint 2

The derivative is `e` inside `[−δ, δ]` and `±δ` outside: that is exactly `np.clip(e, -delta, delta)`. For the loss, `np.where(|e| <= delta, ..., ...)`
picks the piece per element. Both are for the **mean**, so the gradient is divided by `N`.

## Hint 3

```text
e = pred - y
loss = mean( where(|e| <= delta, 0.5*e**2, delta*(|e| - 0.5*delta)) )
grad = clip(e, -delta, delta) / N
```
