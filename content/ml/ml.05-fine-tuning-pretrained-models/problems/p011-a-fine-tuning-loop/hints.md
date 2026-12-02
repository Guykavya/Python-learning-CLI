## Hint 1

Start from your `make_batch` of p010 and the loop of ml.02. What has to happen, in which order, for each batch? Which object must
be told that one step has passed, apart from the optimiser?

## Hint 2

The number of optimiser steps is known in advance: `epochs * ceil(n / bs)`. The schedule needs it to know where the decay ends.
Clip **after** `backward()` and **before** `opt.step()`.

## Hint 3

```text
rng = default_rng(seed); torch.manual_seed(seed)
opt = AdamW([{params ndim>=2, weight_decay: wd}, {params ndim<2, weight_decay: 0}], lr)
sched = get_linear_schedule_with_warmup(opt, int(warmup * steps), steps)
for epoch: model.train(); order = rng.permutation(n)
    for each batch: loss = cross_entropy(model(input_ids=x, attention_mask=m).logits, y)
        zero_grad; backward; clip_grad_norm_(params, clip); opt.step(); sched.step(); total += loss.item() * len(y)
    history.append(total / n)
```
