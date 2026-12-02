## Hint 1

`Counter & Counter` keeps, for every word, the smaller of the two counts: the sum of that is the number of matching word occurrences. Which cases must be handled before dividing?

## Hint 2

```text
common = sum((Counter(words(pred)) & Counter(words(gold))).values())
precision = common / len(pred words); recall = common / len(gold words); F1 = 2PR / (P + R)
```
