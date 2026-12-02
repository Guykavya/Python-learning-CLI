## Hint 1

`DecisionTreeClassifier(max_depth=None)` means no limit, so you can pass `None` straight through. Which data set judges each depth?

## Hint 2

```text
for d in depths:
    m = DecisionTreeClassifier(max_depth=d, random_state=0).fit(X_tr, y_tr)
    rows.append((d, m.score(X_tr, y_tr), m.score(X_val, y_val)))
best: top = max(val); first d with val == top
```
