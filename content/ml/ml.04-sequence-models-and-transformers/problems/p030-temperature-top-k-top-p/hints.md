## Hint 1

Temperature changes the gaps between logits before the softmax: what do the probabilities look like when you divide by 0.01? By 100?
For top-k, `logits.topk(k).values[:, -1]` is the k-th largest value per row.

## Hint 2

For top-p, work in sorted order: `sl, si = logits.sort(descending=True)`, `p = softmax(sl)`. The mass before token `j` is
`p.cumsum(-1) - p`. After masking in sorted order, `scatter(-1, si, ...)` puts the values back at the original positions.

## Hint 3

```text
if temperature <= 0: raise ValueError
logits = logits / temperature
top_k: kth = topk(min(k, V)).values[:, -1, None]; logits[logits < kth] = -inf
top_p: sl, si = sort desc; p = softmax(sl); drop = (cumsum(p) - p) > top_p
       logits = full(-inf).scatter(-1, si, sl with drop -> -inf)
return softmax(logits, -1)
```
