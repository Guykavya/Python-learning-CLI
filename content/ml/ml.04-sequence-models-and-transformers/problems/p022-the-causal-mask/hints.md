## Hint 1

Draw a 4 × 4 grid, rows = query positions, columns = key positions. Which cells may position 2 use? Which `torch` function keeps the
lower triangle of a matrix?

## Hint 2

`torch.tril(torch.ones(T, T, dtype=torch.bool))` is the allowed pattern. `-inf` before the softmax gives weight exactly 0. Why must
the diagonal be allowed (what would row 0 be otherwise)?

## Hint 3

```text
causal_mask: tril(ones(T, T, bool))
causal_self_attention: q, k, v = x @ Wq, x @ Wk, x @ Wv
  scores = q @ k^T / sqrt(d); scores = scores.masked_fill(~causal_mask(T), -inf)
  w = softmax(scores, -1); return w @ v, w
```
