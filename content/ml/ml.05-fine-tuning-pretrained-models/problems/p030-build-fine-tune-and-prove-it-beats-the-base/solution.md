## Approach

The experiment answers one question with three comparisons on the same held-out reviews: is the fine-tuned model better than doing
nothing (majority), than the starting point (base model with its random head), and than the cheapest use of the body (a linear probe
on frozen features)? The order matters: base and probe are measured before fine-tuning modifies the body. The paired bootstrap turns
"1.000 against 0.535" into a difference with an interval.

## Code

```python
"""Fine-tune a tiny BERT and prove it beats the base model: majority, base, probe, fine-tuned, paired intervals."""
import math

import numpy as np
import torch
import torch.nn.functional as F
from transformers import BertConfig, BertForSequenceClassification, get_linear_schedule_with_warmup


def build_model(vocab_size, seed):
    """The stand-in for a pretrained model: a tiny BERT from a config, seeded."""
    torch.manual_seed(seed)
    cfg = BertConfig(vocab_size=vocab_size, hidden_size=32, num_hidden_layers=2, num_attention_heads=2,
                     intermediate_size=64, max_position_embeddings=16, num_labels=2)
    return BertForSequenceClassification(cfg)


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


@torch.no_grad()
def predict(model, ids, pad_id):
    model.eval()
    x, m, _ = make_batch(ids, None, range(len(ids)), pad_id)
    return model(input_ids=x, attention_mask=m).logits.argmax(1).numpy()


def fit_classifier(model, ids, labels, pad_id, epochs, lr, seed=0, bs=32, warmup=0.1, clip=1.0, wd=0.01):
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    named = [(n, p) for n, p in model.named_parameters() if p.requires_grad]
    params = [p for _, p in named]
    opt = torch.optim.AdamW([{"params": [p for _, p in named if p.ndim >= 2], "weight_decay": wd},
                             {"params": [p for _, p in named if p.ndim < 2], "weight_decay": 0.0}], lr=lr)
    steps = epochs * math.ceil(len(ids) / bs)
    sched = get_linear_schedule_with_warmup(opt, int(warmup * steps), steps)
    for _ in range(epochs):
        model.train()
        order = rng.permutation(len(ids))
        for i in range(0, len(order), bs):
            x, m, y = make_batch(ids, labels, order[i:i + bs], pad_id)
            loss = F.cross_entropy(model(input_ids=x, attention_mask=m).logits, y)
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(params, clip)
            opt.step()
            sched.step()
    model.eval()


@torch.no_grad()
def features(model, ids, pad_id):
    """Mean-pooled last hidden states of the frozen body (masked)."""
    model.eval()
    x, m, _ = make_batch(ids, None, range(len(ids)), pad_id)
    h = model.bert(input_ids=x, attention_mask=m).last_hidden_state
    mf = m.unsqueeze(-1).float()
    return (h * mf).sum(1) / mf.sum(1).clamp(min=1)


def linear_probe(model, tr_ids, tr_y, te_ids, pad_id, steps=300, lr=0.05, l2=1e-3):
    """Logistic regression (in torch) on standardised frozen features; returns test predictions."""
    xtr, xte = features(model, tr_ids, pad_id), features(model, te_ids, pad_id)
    mu, sd = xtr.mean(0), xtr.std(0) + 1e-6
    xtr, xte = (xtr - mu) / sd, (xte - mu) / sd
    torch.manual_seed(0)
    lin = torch.nn.Linear(xtr.shape[1], 2)
    opt = torch.optim.Adam(lin.parameters(), lr=lr)
    y = torch.tensor(np.asarray(tr_y), dtype=torch.long)
    for _ in range(steps):
        loss = F.cross_entropy(lin(xtr), y) + l2 * lin.weight.pow(2).sum()
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        return lin(xte).argmax(1).numpy()


def paired(pa, pb, y, n_boot=2000, seed=0):
    pa, pb, y = np.asarray(pa), np.asarray(pb), np.asarray(y)
    ca, cb = pa == y, pb == y
    idx = np.random.default_rng(seed).integers(0, len(y), (n_boot, len(y)))
    diffs = ca[idx].mean(1) - cb[idx].mean(1)
    return float(ca.mean() - cb.mean()), (float(np.percentile(diffs, 2.5)), float(np.percentile(diffs, 97.5)))


def run_experiment(train_ids, train_y, test_ids, test_y, vocab_size, pad_id, seed=0, epochs=22, lr=3e-3):
    """Majority baseline, base model (random head), linear probe and full fine-tuning, all on the held-out split."""
    test_y = np.asarray(test_y)
    values, counts = np.unique(np.asarray(train_y), return_counts=True)
    majority_label = values[np.argmax(counts)]                                # from the TRAINING labels; ties -> smallest
    model = build_model(vocab_size, seed)
    p_base = predict(model, test_ids, pad_id)                                 # the starting point, untrained head
    p_probe = linear_probe(model, train_ids, train_y, test_ids, pad_id)       # frozen body + a new linear classifier
    fit_classifier(model, train_ids, train_y, pad_id, epochs, lr, seed)       # full fine-tuning
    p_ft = predict(model, test_ids, pad_id)
    diff_probe, ci_probe = paired(p_ft, p_probe, test_y, seed=seed)
    diff_base, ci_base = paired(p_ft, p_base, test_y, seed=seed)
    return {
        "n_test": int(len(test_y)),
        "majority": float(np.mean(test_y == majority_label)),
        "base": float(np.mean(p_base == test_y)),
        "probe": float(np.mean(p_probe == test_y)),
        "finetuned": float(np.mean(p_ft == test_y)),
        "diff_vs_base": diff_base, "ci_vs_base": ci_base,
        "diff_vs_probe": diff_probe, "ci_vs_probe": ci_probe,
    }
```

## Complexity

About 150 fine-tuning steps and 300 probe steps on a 20,000-parameter model: about 3 seconds on one CPU thread; the bootstrap is
2 × 2,000 × 200 index lookups.

## Measured (reference, 200 + 200 reviews)

| seed | majority | base | probe | fine-tuned | fine-tuned − base, 95% | fine-tuned − probe, 95% |
|---|---|---|---|---|---|---|
| 0 | 0.535 | 0.535 | 0.995 | 1.000 | [+0.395, +0.535] | [+0.000, +0.015] |
| 1 | 0.465 | 0.535 | 0.980 | 1.000 | [+0.395, +0.535] | [+0.005, +0.040] |
| 2 | 0.510 | 0.510 | 1.000 | 1.000 | [+0.420, +0.555] | [+0.000, +0.000] |

The honest claim: "the fine-tuned model is far better than the base model and the majority baseline (+0.47 on 200 held-out reviews,
interval about +0.40 to +0.54); against a linear probe on the frozen body it is at most slightly better, and on two of three seeds the
difference is not distinguishable from zero." On this synthetic task one word decides the label, so even frozen random features
separate the classes; a task that needs word order (negation, "not good") is where fine-tuning earns its cost, at the price of much
longer training (an earlier test run with negation did not converge reliably within the time budget of a test).

## Another way

The chapter's `ftclf` module (9.2) splits the same steps into reusable functions with a `Config` dataclass, keeps the best epoch on a
validation split, and writes the report and an artefact. Adding training seeds (repeat steps 2–5 with seeds 0–4) would show
whether the probe gap is stable, which a single split cannot.
