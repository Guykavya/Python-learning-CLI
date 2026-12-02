## Walk-through

| t | event | failures | opened_at | state |
|---|---|---|---|---|
| 0 | fail ×2 | 1, 2 | None | closed |
| 0 | fail | 3 (≥ 3) | 0 | open |
| 0 | ask | 3 | 0 | open → refused |
| 31 | wait | 3 | 0 | 31 ≥ 30: half-open |
| 31 | ask, fail | 4 | 31 (failure while half-open) | open |
| 41 | wait, ask | 4 | 31 | 10 < 30: open → refused |
| 66 | wait | 4 | 31 | 35 ≥ 30: half-open |
| 66 | success, ask | 0 | None | closed → allowed |

## The lesson

The trial call at `t = 31` failed, so the provider is still sick: a fresh cool-down from that moment avoids hammering it. The count of failures is not reset by the passing of time, only by a success.
