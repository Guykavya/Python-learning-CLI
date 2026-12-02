# Rolling origins

Chapter section 5.2. A **rolling-origin backtest** repeats the real forecasting situation: pick an origin (a moment "now"), train on what is known up to it, forecast `h` steps, then move the origin forward.

Write `origins(n, initial, step, h)` returning the list of **origins** for a series of `n` observations. An origin is the **number of observations available** when the forecast is made:

- the first origin is `initial` (the smallest training size);
- every next origin is `step` larger;
- every forecast needs its `h` future values: an origin `o` is allowed only if `o + h <= n`.

Raise `ValueError` if there is no origin at all (the series is too short) or if `initial`, `step` or `h` is less than 1.

## Example

```text
origins(n=100, initial=60, step=10, h=14)  ->  [60, 70, 80]        (80 + 14 = 94 <= 100; 90 + 14 = 104 > 100)
origins(n=20, initial=30, step=7, h=14)    ->  ValueError
```
