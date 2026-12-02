## Hint 1

Take the columns one by one and ask for each: "which days does this value use, and is the **latest** of them before today?" `rolling(7).mean()` at row `t` includes `s[t]`. A centred window reaches forward. `shift(-1)` moves tomorrow's value into today's row.

## Hint 2

```text
roll7  : s.shift(1).rolling(7).mean()              shift first, then roll
smooth : s.shift(1).rolling(5).mean()
growth : s.pct_change().shift(1)                   the change that was already known yesterday
z      : lag1 = s.shift(1);  (lag1 - lag1.expanding().mean()) / lag1.expanding().std()
```
