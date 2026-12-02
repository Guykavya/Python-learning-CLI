## Hint 1

Which NumPy function counts how many values fall in each bin, for edges you give it? Why do you divide by the length of **each**
sample and not by one common number?

## Hint 2

What happens to `np.log(q / p)` when a bin is empty in one sample? Which NumPy function puts a floor under every value of an array?

## Hint 3

```text
p = clip(histogram(ref, edges)[0] / len(ref), eps)
q = clip(histogram(cur, edges)[0] / len(cur), eps)
return float(sum((q - p) * log(q / p)))
```
