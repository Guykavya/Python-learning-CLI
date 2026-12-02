# A crude stemmer

Chapter section 2.2. A **stemmer** merges word forms (`charged`, `charging`, `charges`) by cutting suffixes. This crude one tries the suffixes **in the order of the list**, and cuts the first suffix that matches, **provided at least 3 letters remain**. Hand-trace the program and write **every line it prints**, in order, in `answer.txt`.

```python
def crude_stem(w):
    for suf in ("ing", "ed", "es", "ly", "s"):
        if w.endswith(suf) and len(w) - len(suf) >= 3:
            return w[: -len(suf)]
    return w

for w in ["running", "studies", "cats", "is", "happily", "glitches", "news", "bus"]:
    print(f"{w} -> {crude_stem(w)}")
```

## Example

`crude_stem("charged")`: `ing` no, `ed` yes and `7 − 2 = 5 >= 3`, so the stem is `charg` and the line is `charged -> charg`.

## After you answer

Which two words did the stemmer merge or spare **wrongly**, and why do real stemmers (Porter) use more careful rules?
