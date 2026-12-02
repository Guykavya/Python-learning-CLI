## Walk-through

| value | branch | raw seconds | result |
|---|---|---|---|
| '2' | float | 2.0 | 2.0 |
| '1.5' | float | 1.5 | 1.5 |
| date +5 s | date | 5.0 | 5.0 |
| date −60 s | date | −60.0 | 0.0 (clamped) |
| '-3' | float | −3.0 | 0.0 (clamped) |
| '' | empty | | None |
| 'soon' | neither | | None |
| '86400' | float | 86400.0 | 60.0 (capped) |

## The lesson

`None` means "the provider gave no usable advice": the retry loop falls back to its own backoff. `0.0` means "you may retry now". A cap protects you from a header (or a bug) that asks you to wait a day while a user is waiting; the deadline of p011 is the second guard.
