## Hint 1

Split the pairs into two lists, `originals` and `changed`. How many calls to the model do you need then?

## Hint 2

`zip` the two result lists and compare position by position. For directional tests, `"up"` fails when `new <= old`.

## Hint 3

```text
a = list(predict([t for t, _ in pairs])); b = list(predict([c for _, c in pairs]))
return [i for i, (x, z) in enumerate(zip(a, b)) if x != z]
directional: validate expected; fail if (e == "up" and new <= old) or (e == "down" and new >= old)
```
