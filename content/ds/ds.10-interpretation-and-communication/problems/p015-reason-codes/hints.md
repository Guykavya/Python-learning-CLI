## Hint 1

Order the features from the largest contribution down. Walk the list and stop as soon as a contribution is not positive (all the rest are not larger). Which features do you skip while walking, and which ones stop the walk?

## Hint 2

```text
for i in argsort(-phi):
    if phi[i] <= 0: stop
    if names[i] is forbidden or has no text: continue
    add (names[i], texts[names[i]], float(phi[i]));  stop at k reasons
```
