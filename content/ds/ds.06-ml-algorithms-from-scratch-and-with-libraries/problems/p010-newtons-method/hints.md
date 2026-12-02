## Hint 1

`H` is a `(d+1) × (d+1)` matrix. The term `X̃ᵀ diag(v) X̃` can be computed without building `diag(v)`: `(X̃.T * v) @ X̃`. Where does the
`+1` on the diagonal go, and where must it not go?

## Hint 2

```text
reg = identity(d+1); reg[0,0] = 0
loop up to max_steps:
    p = sigmoid(Xt @ theta)
    grad = C * Xt.T @ (p - y) + reg @ theta
    if max|grad| < tol: break
    H = C * (Xt.T * (p*(1-p))) @ Xt + reg
    theta -= solve(H, grad); steps += 1
```
