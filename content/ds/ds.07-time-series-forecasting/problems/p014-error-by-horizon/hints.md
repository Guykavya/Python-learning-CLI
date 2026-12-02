## Hint 1

For one model, which column do you group by, and what do you average? How do you put several such series side by side?

## Hint 2

```text
for each name: (actual - forecast).abs().groupby(bt["horizon"]).mean()   ->  a Series indexed by horizon
pd.DataFrame({name: that series for each name})
```
