## Approach

Gradient descent assumes each batch is a small random sample of the data. Sorted data break that: a batch of one class pushes the
head towards that class, the next hundred steps push it back. Shuffling restores random batches. A new permutation every epoch, from
one seeded generator, keeps the run reproducible.

## Code

The one changed line, inside the epoch loop:

```python
order = rng.permutation(len(ids))
```

## Complexity

Unchanged (a permutation is `O(n)` per epoch).

## Another way

Shuffle the data once, before training (`datasets`: `ds.shuffle(seed=0)`); but a new order every epoch is still better, so the model
never sees the same sequence of batches twice. Always print the label counts of the first batches of a new pipeline.
