## Hint 1

A `while start < len(text)` loop with a step of `size − overlap`. Where exactly must the loop stop so that there is no last chunk made only of overlap?

## Hint 2

```text
if overlap >= size: raise ValueError;  step = size - overlap;  start = 0
while start < len(text): out.append(text[start:start+size].strip()); if start + size >= len(text): break; start += step
return [c for c in out if c]
```
