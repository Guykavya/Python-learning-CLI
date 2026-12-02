# Reproducible shuffling

Chapter sections 4.1 and 4.2. `DataLoader(ds, batch_size, shuffle=True)` draws a new order every epoch from the global random state,
so two runs differ unless that state is fixed. Passing a seeded `torch.Generator` makes the orders depend only on the seed.

Write `make_loader(ds, batch, seed, drop_last=False)` that returns a `DataLoader` over `ds` which:

- shuffles, with the order coming from `torch.Generator().manual_seed(seed)` (not from the global state);
- serves batches of `batch` examples; the last one is smaller unless `drop_last=True`, which drops it.

Then: two loaders made with the same seed give the same order epoch after epoch; different seeds give different orders; and within
one loader, epoch 1 and epoch 2 are different orders.

## Example

```python
ds = TensorDataset(torch.arange(10))
loader = make_loader(ds, 4, seed=0)
[len(b[0]) for b in loader]                          # [4, 4, 2]
[len(b[0]) for b in make_loader(ds, 4, 0, True)]     # [4, 4]
sorted(torch.cat([b[0] for b in loader]).tolist())   # [0, 1, ..., 9]   every example once per epoch
```
