# collate_fn for sequences

Chapter section 4.4. The default `DataLoader` stacks the items of a batch with `torch.stack`, which needs every item to have the same
shape. Sequences of different lengths need a **collate function** that pads them to the longest one and remembers the true lengths
(a model needs them to ignore the padding).

Write `pad_collate(batch)`:

- `batch` is a list of `(seq, label)` pairs: `seq` a 1-D float tensor (length ≥ 1, lengths differ), `label` a Python `int`.
- Return a tuple `(padded, lengths, labels)`:
  - `padded`: float tensor `(B, L_max)`, row `i` is `seq_i` followed by **zeros**;
  - `lengths`: `long` tensor `(B,)` with the true lengths;
  - `labels`: `long` tensor `(B,)`.
- Keep the order of the batch (do not sort by length).

## Example

```python
batch = [(torch.tensor([1.0, 2.0, 3.0]), 0), (torch.tensor([4.0]), 1), (torch.tensor([5.0, 6.0]), 1)]
padded, lengths, labels = pad_collate(batch)
padded.tolist()     # [[1.0, 2.0, 3.0], [4.0, 0.0, 0.0], [5.0, 6.0, 0.0]]
lengths.tolist()    # [3, 1, 2]
labels.tolist()     # [0, 1, 1]
```

Use it as `DataLoader(seqs, batch_size=4, collate_fn=pad_collate)`.
