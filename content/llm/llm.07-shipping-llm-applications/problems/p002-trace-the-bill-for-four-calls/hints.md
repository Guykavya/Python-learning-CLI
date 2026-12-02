## Hint 1

Take the calls one at a time and write down, before any arithmetic, which two things are decided first: the **number of output tokens** actually produced (the cap!) and whether the call **times out**. Only then compute latency and cost.

## Hint 2

For an `ok` call: latency = `ttft + n_out / speed`, cost = `(n_in x price_in + n_out x price_out) / 1,000,000`. Call 1: 0.40 + 120/60 = 2.40 s and (1000 x 1.0 + 120 x 5.0) / 1e6. For call 3 use `n_out = 300`, not 900. For call 4 compute the latency (it is far above 5 s), then print the timeout as the latency and a cost of 0.

## Hint 3

```text
1 chat  : latency 0.40 + 120/60 = ?       cost (1000*1 + 120*5)/1e6 = ?
2 mini  : latency 0.15 + 120/120 = ?      cost (1000*0.2 + 120*1)/1e6 = ?
3 chat  : n_out = min(900, 300) = 300 ... latency 0.40 + 300/60 ...  cost (2000*1 + 300*5)/1e6
4 chat  : would take 0.40 + 600/60 = 10.40 > 5.0  -> prints 5.00 s and $0.000000
total   : add the four latencies and the four costs, format with .2f and .6f
```
