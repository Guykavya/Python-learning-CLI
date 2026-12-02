## Hint 1

`scores[i, j] = q_i · k_j`. Compute the four dot products: `[1, 1]·[1, 0]`, `[1, 1]·[1, 2]`, `[2, 0]·[1, 0]`, `[2, 0]·[1, 2]`.
`d = 2` is the length of a query.

## Hint 2

Row 1 has two equal scores: what does a softmax do with equal inputs? In row 0 the scaled scores differ by `2/√2 = √2`, so the first
weight is `1 / (1 + e^√2)`. The output row is `w_0 · v_0 + w_1 · v_1`.

## Hint 3

```text
causal mask: tril keeps j <= i, so row 0 may only look at key 0 (the other score becomes -inf, weight 0); row 1 sees both keys
```
