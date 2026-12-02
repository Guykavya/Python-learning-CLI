## Hint 1

Order matters: first make sure each user is counted once, then compare the arm sizes with the plan, and only then look at conversion. Which pandas method keeps the first row of each user?

## Hint 2

```text
d = df.drop_duplicates("user", keep="first");  removed = len(df) - len(d)
srm_p = chisquare([n_c, n_t], [total*(1-share), total*share])[1];  if srm_p < 0.001: return {"status": "refused", "reason": "sample ratio mismatch ...", ...}
else: the two-proportion test of p003 on d
```
