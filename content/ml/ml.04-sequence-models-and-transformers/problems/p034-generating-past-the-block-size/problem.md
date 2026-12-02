# Generating past the block size

Chapter sections 8.2 and 9.2. A GPT with a learned position table has `block_size` positions and nothing more: feeding it a longer
sequence fails (the chapter's model raises `ValueError: sequence of 9 tokens exceeds block_size 8`). To write longer texts **without a
cache**, the generator keeps only the **last `block_size` tokens** as the context at every step: a sliding window.

`solution.py` contains the chapter's `next_token_probs`. Write
`generate(model, prompt_ids, n_new, greedy=False, temperature=1.0, top_k=None, top_p=None, seed=0)`:

- raise `ValueError` for an empty prompt;
- `model.eval()`, a `torch.Generator` seeded with `seed`, and run under `torch.no_grad()`;
- repeat `n_new` times: context = the last `model.block_size` ids (fewer at the start); logits of the **last** position; the next id is
  the argmax if `greedy`, else `torch.multinomial(next_token_probs(logits, temperature, top_k, top_p), 1, generator=g)`; append it;
- return the list of ids, prompt included (Python ints).

`model(idx)` maps `(1, T)` ids with `T <= model.block_size` to logits `(1, T, V)`. The test uses the chapter's GPT with `block_size = 8`
and generates `3 × 8 = 24` new tokens, checking each greedy token against the model run by hand on the last 8 ids.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
m = GPT(12, block_size=8, C=16, n_heads=2, n_layers=1)          # the test's model
out = generate(m, [1, 2, 3], 24, greedy=True)
len(out)                                                       # 27
ctx = torch.tensor([out[10:18]])                               # the 8 ids before position 18
out[18] == int(m(ctx)[0, -1].argmax())                         # True
```
