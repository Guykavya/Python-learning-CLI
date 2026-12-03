## Hint 1

If you change the text from the front, what happens to the offsets of the edits that come later? In which order
could you apply the edits so that the offsets that are still waiting stay correct? Before you change anything:
how do you detect two edits that overlap, and when are you allowed to raise the error?

## Hint 2

```
for each edit: if start < 0 or start > end or end > len(source): raise ValueError
ordered = sorted(edits, key=lambda e: (e[0], e[1]))        # stable: same offset keeps the given order
for previous, current in zip(ordered, ordered[1:]):
    if current.start < previous.end: raise ValueError      # all checks BEFORE any change
result = source
for start, end, text in reversed(ordered):
    result = result[:start] + text + result[end:]
return result
```
