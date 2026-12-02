## Hint 1

The derivative of the log loss with respect to `z` is `p − y`. By the chain rule, what is its derivative with respect to `θ`? Then add the
derivative of `½‖w‖²`, which is `w`, but only to the weight entries.

## Hint 2

```text
Xt = [ones, X]
p = sigmoid(Xt @ theta)
grad = C * Xt.T @ (p - y)
grad[1:] += theta[1:]
```
