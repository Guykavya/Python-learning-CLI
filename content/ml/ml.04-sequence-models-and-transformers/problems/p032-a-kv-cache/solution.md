## Approach

Keys and values of past positions depend only on past tokens (the causal mask guarantees it), so they can be computed once and
reused. Each step then costs one position per layer instead of the whole context. Two details make it exact: the new token's
**position embedding** must be its absolute position (the cache length), and the **mask** must let the new query see every cached key.
The prompt is processed once, in one batched call, which fills the cache with all its positions.

## Code

The two changed spots in the model:

```python
        if cache is not None:                                           # generation: x holds only the NEW tokens
            if cache["k"] is not None:
                k, v = torch.cat([cache["k"], k], dim=2), torch.cat([cache["v"], v], dim=2)
            cache["k"], cache["v"] = k, v
        start = 0 if caches is None or caches[0]["k"] is None else caches[0]["k"].shape[2]
```

and the sampler:

```python

@torch.no_grad()
def sample_cached(model, prompt_ids, n_new, temperature=1.0, top_k=None, top_p=None, seed=0):
    """Same tokens as sample(), but each step feeds only the new token and reuses the cached keys and values."""
    if len(prompt_ids) + n_new > model.block_size:
        raise ValueError("the cached version cannot slide the window: prompt + new tokens must fit in block_size")
    model.eval()
    g = torch.Generator().manual_seed(seed)
    caches = model.new_caches()
    ids = list(prompt_ids)
    logits = model(torch.tensor([ids]), caches)[:, -1]                  # the prompt is processed ONCE, filling the caches
    for _ in range(n_new):
        if temperature == 0:
            nxt = logits.argmax(-1, keepdim=True)
        else:
            nxt = torch.multinomial(next_token_probs(logits, temperature, top_k, top_p), 1, generator=g)
        ids.append(int(nxt))
        logits = model(nxt, caches)[:, -1]                              # ONE token in, one set of logits out
    return ids
```

## Complexity

Uncached: generating `n` tokens processes `O(n²)` positions in total (the chapter counted 102,825 for 450 tokens). Cached: `O(n)`
positions, each attending over at most `n` keys. Memory: the cache holds `2 · layers · heads · T · d` numbers per sequence, growing
linearly with the context, the dominant memory cost of large models at inference.

## Another way

Production servers pre-allocate the cache for the maximum length (or page it in blocks, as vLLM does) instead of concatenating, which
copies the whole cache every step. Grouped-query attention shares one key/value head between several query heads to shrink the cache.
