## Hint 1

Which indices are wrong? `np.where(pred != y)[0]`. How do you sort them by confidence, high first, keeping index order on ties?

## Hint 2

`sorted(wrong, key=lambda i: (-conf[i], i))` sorts by confidence descending, then index ascending. (`np.argsort(-conf[wrong])` is
not guaranteed to keep ties in order unless you pass `kind="stable"`.)

## Hint 3

```text
pred = probs.argmax(1); conf = probs.max(1); wrong = where(pred != y)
order = sorted(wrong, key=(-conf, index))[:k]; build the dicts with int()/float() conversions
```
