# fit with early stopping

Chapter sections 6.1 and 7.1 (and ml.01's early stopping). `fit` trains for several epochs and watches the validation loss. With
**early stopping** it remembers the weights of the best epoch, stops when the validation loss has not improved for `patience` epochs
in a row, and **puts the best weights back** before returning.

Write `fit(model, train_loader, val_loader, epochs=20, lr=2e-3, patience=None)`:

- Optimiser `torch.optim.AdamW(model.parameters(), lr=lr)`, loss `nn.CrossEntropyLoss()`.
- Each epoch: one training pass over `train_loader`, then one evaluation pass over `val_loader` (eval mode, no grad). The validation
  loss is the mean loss **per example** (batch losses weighted by batch size), and the validation accuracy is correct / examples.
- Return the history: a list with one dict per epoch run, `{"epoch": 1, "train_loss": ..., "val_loss": ..., "val_acc": ...}` (floats,
  epochs counted from 1).
- With `patience` (an int): an epoch **improves** when `val_loss < best - 1e-6`. Keep a **copy** of the `state_dict` at each
  improvement. After `patience` epochs in a row without improvement, stop. Before returning, load the best copy into `model`.
- With `patience=None`: run all `epochs` and leave the final weights.

You may paste your `run_epoch` from p021 into `solution.py` and use it.

## Example

```text
epoch  val_loss
1      0.90     best so far: copy the weights
2      0.70     best so far: copy
3      0.72     1 epoch without improvement
4      0.75     2 epochs without improvement -> patience=2 reached: stop
history has 4 entries; the model ends with the weights of epoch 2
```

The tests train a small MLP on the 8×8 digits (`fixtures/digits.npz`, loaded by the test) and expect accuracy ≥ 0.80 on held-out
digits; they also build a validation set whose loss gets worse, and check that the returned model has the best epoch's validation loss.
