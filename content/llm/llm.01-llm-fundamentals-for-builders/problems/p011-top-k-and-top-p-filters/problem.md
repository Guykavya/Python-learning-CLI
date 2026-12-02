# Top-k and top-p filters

Chapter section 4.3. Two filters cut off the unlikely tail of a distribution **before** a token is drawn:

- **top-k**: keep the `k` most probable tokens;
- **top-p** (nucleus): keep the smallest set of most probable tokens whose probabilities add up to **at least** `p`.

Both **renormalise** what is left so it sums to 1. Write `top_k(dist, k)` and `top_p(dist, p)`; `dist` is a dict `{token: probability}` and the result is a dict.

Rules (fixed so that the tests can check exactly):

- order the tokens by **probability descending, ties by token ascending** (alphabetically);
- `top_k`: keep the first `k` in that order (`k ≥ 1`, else `ValueError`; a `k` larger than the number of tokens keeps all);
- `top_p`: `0 < p ≤ 1` (else `ValueError`). Walk the ordered tokens, adding each to the kept set and its probability to a running total; **stop as soon as the total is at least `p − 1e-9`** (the small tolerance protects against floating-point sums like `0.1 + 0.2`). At least one token is always kept; `p = 1.0` keeps every token;
- the result keeps the ordered tokens' order (dict insertion order) and its probabilities sum to 1.

## Example

```text
dist = {"cat": 0.4, "dog": 0.3, "mouse": 0.2, "fish": 0.1}
top_k(dist, 2)    -> {"cat": 0.571..., "dog": 0.428...}
top_p(dist, 0.6)  -> {"cat": 0.571..., "dog": 0.428...}   (0.4 < 0.6, 0.4 + 0.3 = 0.7 ≥ 0.6)
```
