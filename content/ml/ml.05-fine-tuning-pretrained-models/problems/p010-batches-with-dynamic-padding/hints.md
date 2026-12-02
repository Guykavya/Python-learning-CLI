## Hint 1

Select the sequences first: `seqs = [ids[i] for i in idx]`. What is `L` then?

## Hint 2

Start from `torch.full((B, L), pad_id, dtype=torch.long)` and `torch.zeros((B, L), dtype=torch.long)`, then copy each sequence into
the start of its row.

## Hint 3

```text
for j, s in enumerate(seqs): x[j, :len(s)] = tensor(s); m[j, :len(s)] = 1
y = None if labels is None else tensor([labels[i] for i in idx])
```
