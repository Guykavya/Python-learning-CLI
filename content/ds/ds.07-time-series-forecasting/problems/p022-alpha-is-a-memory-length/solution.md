## Walk-through

Levels 10, 11, 9.5, 11.75, 11.375. The forecast of every future day is the last level. `1 / 0.5 = 2.0` days is the average age of the data the level is built from, and the
weights fall by half at each step back (`0.5, 0.25, 0.125, …`, summing to 1 in the limit).

## The lesson

`α` is a **memory length**: a large `α` (short memory, average age `1/α` days) follows the data closely and chases noise; a small `α` averages over a long past and reacts slowly. On a weekly series SES alone
is poor for any `α` because the weekly swing is far larger than the trend it tracks (chapter section 7.3): that is why Holt-Winters adds seasonal states.
