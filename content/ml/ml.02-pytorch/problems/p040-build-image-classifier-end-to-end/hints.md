## Hint 1

Build it in the order of the tests, and run them after each piece: `load_data` first (the data tests), then `SmallCNN` (the sanity
tests), then `run_epoch` and `train_model`, then `evaluate`, then the artefact. Most pieces are earlier problems of this module: p015,
p021, p022, p024, p029, p032, p039. Which of them do you already have?

## Hint 2

The stratified split without sklearn: for each class `c`, `idx = rng.permutation(np.flatnonzero(y == c))`; the first
`round(0.25 * len(idx))` go to one part, the rest to the other. Do it once on all rows (test vs rest) and again on the rest (val vs
train), with the **same** generator. Compute `mean`, `std` from `X[train] / 16` only, then normalise all three splits with them.

## Hint 3

```text
load_data: rng = default_rng(seed); rest, test = strat(y, 0.25); tr, va = strat(y[rest], 0.25) -> map back to row numbers
           mean, std = training pixels / 16; each split -> tensor(((X/16 - mean) / std).reshape(-1, 1, 8, 8)), tensor(y)
train_model: seed_everything; loader(ImageDataset(train, augment), shuffle, seeded generator); SmallCNN; AdamW; Cosine
             for each epoch: run_epoch train, run_epoch val, sched.step, history, early stopping with a cloned best state
             load best state; return model.eval(), history
evaluate: softmax -> pred, conf; confusion via bincount; recall with 0 for empty rows; mistakes sorted by -confidence
```
