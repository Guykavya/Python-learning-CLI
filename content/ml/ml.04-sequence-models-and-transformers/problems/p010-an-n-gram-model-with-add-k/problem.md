# An n-gram model with add-k

Chapter section 3.2. Before any neural network, the honest baseline: estimate `P(next | previous n-1 tokens)` by **counting**, with
additive smoothing `k` so that unseen events do not get probability zero:

```
p(next | context) = (count(context, next) + k) / (count(context) + k * V)
```

Write `ngram_val_loss(train, val, n, k, V)` in `solution.py`. `train` and `val` are sequences of int token ids (lists, NumPy arrays or
1-D tensors), `V` the vocabulary size, `n >= 1`, `k > 0`.

- Counting on `train`: for every position `i >= n-1`, the context is the `n-1` tokens before it, `train[i-n+1 : i]`, and the next token is
  `train[i]`. `count(context, next)` counts these pairs; `count(context)` counts how often the context occurs **followed by a token**
  (so a context at the very end of `train` is not counted). For `n = 1` the context is empty and `count(context) = len(train)`.
- The loss: the mean of `-ln p(val[i] | val[i-n+1 : i])` over every position `i >= n-1` of `val`.
- **The chapter's fallback rule for an unseen context**: there is no special case. Both counts are 0, so the formula gives
  `k / (k V) = 1/V`, a uniform guess.

Return a Python float. Standard library (or NumPy) only.

## Example

```python
train = [0, 1, 0, 1, 0, 2]
ngram_val_loss(train, [0, 1, 2, 2], n=2, k=1.0, V=3)
# contexts in train: 0 is followed by something 3 times (by 1 twice, by 2 once), 1 twice (by 0 twice)
# val pairs: (0 -> 1): (2 + 1) / (3 + 3) = 0.5;  (1 -> 2): (0 + 1) / (2 + 3) = 0.2;  (2 -> 2): context 2 never seen: 1/3
# loss = -(ln 0.5 + ln 0.2 + ln(1/3)) / 3 = 1.1337...
```
