## Hint 1

`sigmoid(2) = 1 / (1 + e^(−2)) = 1 / 1.135335`. Then the derivative is `s·(1 − s)`. What is `s·(1 − s)` when `s` is very close to 1?

## Hint 2

`d_sigmoid(2) ≈ 0.880797 × 0.119203 ≈ 0.104994`. The loop multiplies this same number in again on every pass: after `k` passes the
factor is `0.104994^k`. Round each one to 3 significant digits for `:.2e`.

## Hint 3

`0.104994² ≈ 0.011024`, `³ ≈ 0.0011574`, `⁴ ≈ 0.00012152`, `⁵ ≈ 0.000012759`. ReLU's derivative is exactly 1 for `z > 0`, and
`1.0 ** 5` is `1.0`.
