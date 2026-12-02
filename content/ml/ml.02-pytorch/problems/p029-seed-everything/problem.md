# seed_everything

Chapter sections 6.1 and 8.3. Training uses three random number generators that do not know about each other: Python's `random`,
NumPy's global generator, and torch's global generator (initial weights, dropout, `DataLoader` shuffling without a `generator`).
Seeding only one of them leaves the others random.

Write `seed_everything(seed)` that seeds all three, so that after `seed_everything(s)`:

- `random.random()`, `np.random.rand()` and `torch.rand(1)` give the same values every time for the same `s`;
- a freshly built `nn.Linear` has the same initial weights;
- a `DataLoader(ds, batch_size=8, shuffle=True)` without a generator serves the same first batch;
- a different seed gives different values.

## Example

```python
seed_everything(0); a = (random.random(), np.random.rand(), nn.Linear(4, 2).weight.clone())
seed_everything(0); b = (random.random(), np.random.rand(), nn.Linear(4, 2).weight.clone())
a[0] == b[0], a[1] == b[1], torch.equal(a[2], b[2])     # (True, True, True)
```
