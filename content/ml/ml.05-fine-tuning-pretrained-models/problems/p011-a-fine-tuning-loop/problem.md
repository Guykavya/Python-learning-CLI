# A fine-tuning loop

Chapter sections 4.1 and 4.2. Fine-tuning is the PyTorch loop of ml.02 with the recipe of 4.1: AdamW, a short linear **warm-up**,
linear **decay** to zero, **gradient clipping**, weight decay on weight matrices only, and a fresh shuffle every epoch.

Write `fit_classifier(model, ids, labels, pad_id, epochs, lr, seed=0, bs=32, warmup=0.1, clip=1.0, wd=0.01)`:

- `model` is a `BertForSequenceClassification`; `ids` a list of token-id lists (different lengths), `labels` a list of ints;
- every epoch: `model.train()`, a new order `np.random.default_rng(seed).permutation(...)` (one generator, created once), batches of
  `bs` with dynamic padding and the attention mask (write your own `make_batch`, as in p010), cross-entropy on `.logits`,
  `zero_grad`, `backward`, `torch.nn.utils.clip_grad_norm_` with max norm `clip`, `opt.step()`, `sched.step()`;
- optimiser: `torch.optim.AdamW` over the parameters with `requires_grad`, two groups: weight decay `wd` for parameters with
  `ndim >= 2`, 0 for biases and LayerNorm; schedule: `transformers.get_linear_schedule_with_warmup(opt, int(warmup * steps), steps)`
  with `steps = epochs * ceil(len(ids) / bs)`;
- call `torch.manual_seed(seed)` at the start too (dropout masks), so the same seed gives exactly the same model;
- return the list of mean training losses, one per epoch, and leave the model in `eval()` mode.

The tests train a tiny BERT (built from a config) on a synthetic sentiment set: each review is 3 to 6 filler words plus one positive
or negative word. They check that it overfits 16 examples, reaches **held-out accuracy ≥ 0.9** on 200 new examples (the reference
reaches 1.0 on seeds 0, 1 and 2), and is reproducible. Use only torch, NumPy and transformers (no scikit-learn, SciPy, pandas or
`datasets`: with torch loaded they do not fit in the runner's 1 GiB memory limit).

## Example

```python
history = fit_classifier(model, train_ids, train_y, pad_id=0, epochs=22, lr=3e-3, seed=0)
len(history)              # 22
history[0], history[-1]   # about 0.69 (= ln 2, a coin flip) and below 0.01 on this easy set
```
