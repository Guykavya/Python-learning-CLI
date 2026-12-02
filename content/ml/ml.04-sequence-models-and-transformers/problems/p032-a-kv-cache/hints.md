## Hint 1

At generation step `t` the model receives one token. Which of `q`, `k`, `v` does that token's attention need from the **past**? Why
is the past query never needed again?

## Hint 2

`torch.cat([cache["k"], k], dim=2)` puts the past in front of the new keys; storing the result makes the cache one longer every call.
For the positions: the new token is at absolute position "number of cached positions", so `self.pos(torch.arange(start, start + T))`.

## Hint 3

```text
attention: if cache is not None:
               if cache["k"] is not None: k = cat([cache["k"], k], 2); v = cat([cache["v"], v], 2)
               cache["k"], cache["v"] = k, v
GPT:       start = 0 if caches is None or caches[0]["k"] is None else caches[0]["k"].shape[2]
sample_cached: check length; eval; g = Generator(seed); caches = new_caches()
               logits = model(tensor([ids]), caches)[:, -1]
               repeat n_new: nxt = argmax or multinomial(next_token_probs(logits, ...), 1, generator=g)
                             ids.append(int(nxt)); logits = model(nxt, caches)[:, -1]
```
