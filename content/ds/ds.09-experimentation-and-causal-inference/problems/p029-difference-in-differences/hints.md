## Hint 1

Group by `treated` and `post` and take the mean of `y`: four numbers. A "difference in differences" is a difference of two differences: which two?

## Hint 2

```text
m = df.groupby(["treated", "post"])["y"].mean()
did = (m[1,1] - m[1,0]) - (m[0,1] - m[0,0])
post_difference = m[1,1] - m[0,1];  before_after_treated = m[1,1] - m[1,0]
```
