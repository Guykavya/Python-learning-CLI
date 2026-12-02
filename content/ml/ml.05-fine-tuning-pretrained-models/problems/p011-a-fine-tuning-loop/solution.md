## Approach

The recipe of chapter 4.1 written out: the new head produces large, noisy gradients at first, so the learning rate rises from 0
(warm-up) and clipping caps rare large gradients; the linear decay settles the weights at the end. Weight decay applies to matrices
only. One seeded generator gives a new, reproducible order each epoch.

## Code

```python
import math

import numpy as np
import torch
import torch.nn.functional as F
from transformers import get_linear_schedule_with_warmup


def make_batch(ids, labels, idx, pad_id):
    seqs = [ids[i] for i in idx]
    L = max(map(len, seqs))
    x = torch.full((len(seqs), L), pad_id, dtype=torch.long)
    m = torch.zeros((len(seqs), L), dtype=torch.long)
    for j, s in enumerate(seqs):
        x[j, :len(s)] = torch.tensor(s)
        m[j, :len(s)] = 1
    y = None if labels is None else torch.tensor(np.asarray(labels)[list(idx)], dtype=torch.long)
    return x, m, y


def fit_classifier(model, ids, labels, pad_id, epochs, lr, seed=0, bs=32, warmup=0.1, clip=1.0, wd=0.01):
    """Fine-tune every trainable parameter with AdamW, linear warm-up then linear decay, gradient clipping.
    Returns the mean training loss of each epoch."""
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)                                                   # dropout masks
    named = [(n, p) for n, p in model.named_parameters() if p.requires_grad]
    params = [p for _, p in named]
    opt = torch.optim.AdamW([{"params": [p for _, p in named if p.ndim >= 2], "weight_decay": wd},
                             {"params": [p for _, p in named if p.ndim < 2], "weight_decay": 0.0}], lr=lr)
    steps = epochs * math.ceil(len(ids) / bs)
    sched = get_linear_schedule_with_warmup(opt, int(warmup * steps), steps)
    history = []
    for _ in range(epochs):
        model.train()
        order = rng.permutation(len(ids))                                     # a new seeded shuffle every epoch
        total = 0.0
        for i in range(0, len(order), bs):
            x, m, y = make_batch(ids, labels, order[i:i + bs], pad_id)
            loss = F.cross_entropy(model(input_ids=x, attention_mask=m).logits, y)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, clip)
            opt.step()
            sched.step()
            total += loss.item() * len(y)
        history.append(total / len(order))
    model.eval()
    return history
```

## Complexity

`epochs · ceil(n / bs)` optimiser steps, each a forward and backward pass over a `(bs, L)` batch. Here about 150 steps take 1 to 3
seconds on one CPU thread.

## Another way

`Trainer` with `TrainingArguments(learning_rate=..., warmup_steps=..., lr_scheduler_type="linear", weight_decay=...)` and
`DataCollatorWithPadding` runs the same loop (chapter 4.4). Writing it once yourself is what lets you debug it.
