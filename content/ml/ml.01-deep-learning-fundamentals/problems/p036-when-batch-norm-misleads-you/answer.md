## Model answer

In **training** mode a batch-norm layer standardises each feature with the **mean and variance of the current mini-batch**, then
applies the learned `γ` and `β`. It also updates **running averages** of those means and variances. In **evaluation** mode it must
not depend on the other examples in the batch, so it uses the running averages instead.

(a) The most likely cause is that production calls the model in **training mode**. With one request per call, the "batch" has one
example: its mean is the example itself, `x − μ = 0`, and every output collapses to `β` (or the code divides `0/0`). In batches of
256 the batch statistics happen to be close to the running ones, so the bug stays hidden during validation. The fix: call the model in
evaluation mode (`train=False`, `model.eval()` in PyTorch) for every prediction. Our layer raises `ValueError` for a batch of one in
training mode precisely to expose this.

(b) With 4 examples the batch mean and variance are **very noisy estimates**: each example is normalised by different numbers
depending on which 3 others it shares the batch with. The gradient becomes noisy, and the running averages, built from those noisy
estimates, match the full data poorly, so evaluation differs from training. Below about 16 examples per batch, batch norm hurts.

(c) **Layer normalisation** normalises over the **features of one example** instead of over the batch. It needs no other examples
and no running averages, so it behaves **identically in training and evaluation** and does not care about batch size. That suits
sequences of varying length and batches of any size, which is why transformers use it.

A further trap is **distribution shift**: the running statistics come from the training data. If production data have a different
scale or mean (a new sensor, a different camera), every input is mis-normalised.

**Checklist: your answer should mention**
- [ ] ★ training uses batch statistics; evaluation uses the running averages
- [ ] ★ (a): the model is left in training mode at prediction time; one example gives `x − μ = 0`; fix: evaluation mode
- [ ] (b): tiny batches give noisy statistics, noisy training and poor running averages (below about 16 hurts)
- [ ] (c): layer norm normalises over the features of one example; no batch, no running statistics, same in train and eval
- [ ] distribution shift: running statistics from training data mis-normalise different production data

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
