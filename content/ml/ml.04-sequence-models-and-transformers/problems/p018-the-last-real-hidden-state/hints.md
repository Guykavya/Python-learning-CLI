## Hint 1

For one sequence the answer is `outputs[b, lengths[b] - 1]`. Advanced indexing can take one index tensor per axis: if you index the
batch axis with `[0, 1, ..., B-1]` and the time axis with `[l_0 - 1, l_1 - 1, ...]`, what shape comes out?

## Hint 2

`outputs[rows, cols]` with two index tensors of shape `(B,)` picks `B` vectors, pairing the indices element by element. Make sure
`lengths` is a long tensor (a list works too after `torch.as_tensor`).

## Hint 3

```text
idx = as_tensor(lengths).long() - 1
return outputs[arange(B), idx]
```
