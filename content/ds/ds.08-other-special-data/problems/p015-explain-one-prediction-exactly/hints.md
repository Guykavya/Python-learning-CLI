## Hint 1

`vec.transform([text])` is a one-row sparse matrix; its `.indices` are the columns that are non-zero and `.data` their TF-IDF values. For the class you predicted, what is the contribution of each of those columns? And what do the binary models store in `coef_`?

## Hint 2

```text
x = vec.transform([text]);  coefs, intercepts = clf.coef_, clf.intercept_  (binary: stack [-w, +w] and [-b, +b])
scores = intercepts + x @ coefs.T;  best = argmax
contributions = {name[j]: value * coefs[best][j] for j, value in zip(x.indices, x.data)}
```
