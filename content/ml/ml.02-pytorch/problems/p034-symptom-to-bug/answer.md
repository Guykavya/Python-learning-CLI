## Model answer

**1. NaN: learning rate too high (or a numerical blow-up it triggers).** Each step overshoots; the weights grow until a logit overflows
or a `log(0)` appears, and one `nan` spreads to every weight at the next update. The 10× smaller rate working is the confirmation.
*Check:* log the loss and the gradient norm every step (`clip_grad_norm_` returns it): it grows before the `nan`; `torch.isfinite(loss)`
fails first at a specific step. *Fix:* lower the rate, add gradient clipping, use a stable loss on logits (`CrossEntropyLoss`,
`BCEWithLogitsLoss`), and check the inputs for `nan`/`inf`.

**2. Stuck at ln 10: the model's output ignores the input / the parameters are not being updated.** 2.30 = ln 10 is exactly the loss
of uniform predictions, so the model learned nothing. Typical causes: `optimizer.step()` missing, the optimiser built on a different
model (or before `.to(device)` replaced the parameters, or an empty `parameters()` from a plain Python list of layers), the learning rate
0 or tiny, or every gradient zero (dead ReLUs, a `.detach()` on the whole output). *Check:* overfit **one** batch for 100 steps: the loss
must reach ~0; print a weight before and after one step (`torch.equal` should be False); print `sum(p.numel() for p in model.parameters())`
and the parameters that have `grad is None`.

**3. Train ≫ validation: overfitting.** The network memorises the training set; after epoch 4 it fits noise, so validation gets worse.
*Check:* plot train and validation loss per epoch: they separate at epoch 4. Also confirm validation runs in `model.eval()` (dropout and
batch norm in train mode make validation pessimistic and noisy). *Fix:* early stopping with the best weights restored (p022), weight
decay, dropout, data augmentation, a smaller model or more data.

**4. Oscillates per batch: sorted data without shuffling.** Each batch holds one class, so each step pulls the model towards predicting
that class; the next class's batches pull it elsewhere. The model never sees a mixed batch, so it cannot learn to separate classes.
*Check:* print the labels of the first few batches (`[set(yb.tolist()) for xb, yb in itertools.islice(loader, 4)]`): one class each.
*Fix:* `shuffle=True` (with a seeded generator, p016).

**5. Early layers frozen: a `.detach()` (or `torch.no_grad`, `.item()`, a NumPy round trip) inside `forward`.** The graph is cut after
layer 3, so backpropagation stops there and the earlier layers keep their random weights; only the last layer learns on random
features, which is slow and mediocre. *Check:* after one backward, list `[n for n, p in model.named_parameters() if p.grad is None]`
(p037); it names exactly the cut-off layers. Also, the model cannot overfit one batch (p036). *Fix:* remove the detach. If freezing was
intended, set `requires_grad_(False)` deliberately instead.

**6. Slow and worse: softmax before `CrossEntropyLoss`.** `CrossEntropyLoss` applies log-softmax itself, so the model computes
`log_softmax(softmax(z))`. Probabilities lie in [0, 1], so the second softmax can never become confident: the loss has a floor well above
0 (around 1.5 here) and its gradients are squashed, so training is slower and ends worse, with no error. *Check:* print the model's
output for a batch: rows that sum to 1 and lie in [0, 1] are probabilities, not logits; compare the loss with the correct pairing on
the same batch. *Fix:* return raw logits from `forward`; apply softmax only when you need probabilities at prediction time.

**Checklist: your answer should mention**
- [ ] ★ for every story a cheap **check** that confirms the cause before any fix
- [ ] 1: learning rate too high → overshoot → overflow/`nan`; check: loss and gradient norm per step, `isfinite`; fix: lower lr, clip
- [ ] 2: 2.30 = ln 10 = uniform predictions: no learning; check: overfit one batch, weights before/after a step, `grad is None` list
- [ ] 3: overfitting; check: train vs validation curves (and eval mode during validation); fix: early stopping, regularisation, more data
- [ ] 4: sorted data without shuffling → single-class batches; check: labels of the first batches; fix: `shuffle=True`
- [ ] 5: `.detach()`/graph cut inside `forward`; check: parameters with `grad is None` after one backward; fix: remove it
- [ ] 6: softmax before `CrossEntropyLoss` (double softmax): loss floor and squashed gradients, no error; fix: return logits

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
