# A KV cache

Chapter section 8.3. When a model generates text one token at a time, re-running it on the whole context at every step recomputes the
keys and values of all earlier positions, which have not changed. A **KV cache** keeps them: each step processes only the **new**
token, appends its key and value to the cache, and lets its query attend to every cached key. The result must be **identical**.

`solution.py` holds the chapter's GPT (section 7.2) with three pieces missing, plus the uncached `sample` (given, do not change it):

1. **`CausalSelfAttention.forward(x, cache=None)`**: `cache` is `None` (training: nothing changes) or a dict `{"k": ..., "v": ...}`
   whose values are `None` at first. When a cache is given, put its stored keys and values (if not `None`) **in front of** the new
   `k` and `v` along the time axis (`dim=2` of `(B, h, T, d)`), then store the result back in `cache["k"]` and `cache["v"]`. The mask
   that follows is already general: query `i` of the new tokens sits at absolute position `S - T + i`.
2. **`GPT.forward(idx, caches=None)`**: the new tokens' positions must continue after the cached ones: `start` = the number of
   positions already in the cache (`caches[0]["k"].shape[2]`), 0 when there is no cache or it is still empty.
3. **`sample_cached(model, prompt_ids, n_new, temperature=1.0, top_k=None, top_p=None, seed=0)`**: raise `ValueError` when
   `len(prompt_ids) + n_new > model.block_size` (the cache cannot slide the window). Otherwise: `model.eval()`, a generator seeded with
   `seed`, `caches = model.new_caches()`, run the **whole prompt once** with the caches, then for each new token pick it exactly like
   `sample` does (argmax when `temperature == 0`, else `torch.multinomial(next_token_probs(...), 1, generator=g)`), append it, and run
   the model on **that one token** with the caches. Return the list of ids (prompt + new). Decorate it with `@torch.no_grad()`.

The tests: incremental logits equal the full forward (float64, `atol=1e-10`); the cache grows by one position per token; greedy and
seeded sampling give exactly the same tokens as `sample`.

Use only torch (no scikit-learn, SciPy or pandas: with torch loaded they do not fit in the runner's memory cap).

## Example

```python
torch.manual_seed(0)
m = GPT(20, block_size=32, C=32, n_heads=4, n_layers=2).eval()
caches = m.new_caches()
m(torch.tensor([[1, 2, 3, 4, 5]]), caches)
caches[0]["k"].shape                                # torch.Size([1, 4, 5, 8])  = (B, heads, T so far, d)
m(torch.tensor([[6]]), caches)
caches[0]["k"].shape                                # torch.Size([1, 4, 6, 8])
sample_cached(m, [1, 2, 3], 10, temperature=0) == sample(m, [1, 2, 3], 10, temperature=0)   # True
```
