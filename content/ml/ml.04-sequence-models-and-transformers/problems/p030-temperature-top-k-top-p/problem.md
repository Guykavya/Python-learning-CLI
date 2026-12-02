# Temperature, top-k, top-p

Chapter section 8.2. How you pick the next token matters as much as the model. Write the chapter's
`next_token_probs(logits, temperature=1.0, top_k=None, top_p=None)` in `solution.py`. `logits` is `(B, V)`; return the probabilities
`(B, V)` the next token is drawn from. Apply the steps **in this order**:

1. **Temperature**: if `temperature <= 0` raise `ValueError` (greedy decoding is a separate code path); otherwise divide the logits by it.
2. **Top-k** (if `top_k` is not `None`): keep the `min(top_k, V)` largest logits; set the others to `-inf`. Keep every logit equal to
   the k-th largest (the chapter's `logits < kth` rule).
3. **Top-p** (if `top_p` is not `None`): sort the remaining probabilities in descending order and keep a token if the probability
   mass of the tokens **before** it is at most `top_p`: drop it when `cumsum - p > top_p`. The most likely token is always kept.
4. Softmax of what is left.

Every row of the result sums to 1, and dropped tokens have probability exactly 0.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
toy = torch.tensor([[4.0, 3.0, 2.0, 1.0, 0.0, -1.0]])
next_token_probs(toy)                    # [[0.634, 0.233, 0.086, 0.032, 0.012, 0.004]] (rounded)
next_token_probs(toy, temperature=0.5)   # [[0.865, 0.117, 0.016, 0.002, 0.000, 0.000]]
next_token_probs(toy, top_k=2)           # [[0.731, 0.269, 0, 0, 0, 0]]
next_token_probs(toy, top_p=0.9)         # [[0.665, 0.245, 0.090, 0, 0, 0]]
```
