## Hint 1

You have written every piece already: the tokeniser (problem 1, but strict), `get_batch` (9), the block (27), the cached attention
and sampler (32), the filters (30), sliding-window generation (34). Start by copying them into one file, then make the names and
signatures match the list in the statement. Run the tests one at a time (`pytest -k vocab`, `-k shape`, ...).

## Hint 2

Order of construction in `GPT.__init__`: embeddings, blocks, final norm, head, **tie** the head, `self.apply(self._init)`, then
re-initialise the residual projections. Tying before `apply` matters: otherwise the head gets its own random weights first. For
determinism, every random draw in `train` must come from seeded sources (`seed_everything` and the batch generator).

## Hint 3

```text
train: seed_everything(cfg.seed); gen = Generator().manual_seed(cfg.seed); opt = make_optimizer(model, cfg)
       sched = LambdaLR(opt, lambda s: min(1, (s+1)/warmup) * (0.1 + 0.9*0.5*(1 + cos(pi*s/steps))))
       repeat steps: model.train(); x, y = get_batch(...); loss = CE(model(x).reshape(-1, V), y.reshape(-1))
                     opt.zero_grad(); loss.backward(); clip_grad_norm_(..., cfg.clip); opt.step(); sched.step(); hist.append(loss.item())
generate: check prompt and length; eval; g = Generator(seed); caches = new_caches() if use_cache
          logits = model(tensor([ids if use_cache else ids[-block:]]), caches)[:, -1]
          repeat: pick (argmax or multinomial with g); append; logits = model(nxt, caches) or model(last block)
```
