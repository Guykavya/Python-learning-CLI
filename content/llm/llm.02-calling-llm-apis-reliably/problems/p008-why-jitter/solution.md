## Walk-through

| client | start | arrivals | slots |
|---|---|---|---|
| 1, 2, 3 | 0.0 | 1.0, 3.0, 7.0 | 1, 3, 7 |
| 4 | 0.4 | 1.4, 3.4, 7.4 | 1, 3, 7 |

Every slot that is used receives all four clients: 3 slots, the busiest with 4 requests.

## The lesson

Deterministic backoff turns one outage into repeated waves: the provider sees nothing, then everybody at once, exactly when it is fragile. Even clients that failed at slightly different times stay synchronised. Full jitter spreads each wave across the whole interval from 0 to the ceiling: the chapter's 1,000 clients went from 1,000 requests in the busiest 0.1-second slot to 321, over 144 slots instead of 5.
