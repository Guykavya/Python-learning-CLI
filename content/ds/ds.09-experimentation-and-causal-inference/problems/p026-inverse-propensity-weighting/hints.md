## Hint 1

Three steps: a model of the **treatment** (logistic regression) gives `e`; the weights follow from `e` and the treatment actually received; the estimate is a difference of **weighted** means. Why do you need to clip `e` before inverting it?

## Hint 2

```text
e = clip(LogisticRegression(C=1e6).fit(X, t).predict_proba(X)[:, 1], clip, 1 - clip)
w = where(t == 1, 1/e, 1/(1 - e));  effect = average(y[t==1], weights=w[t==1]) - average(y[t==0], weights=w[t==0])
ess = sum(w)**2 / sum(w**2)
```
