## Hint 1

Batch 1: the worker is free at 0 and request 0 arrived at 0, so `start = 0`. Which arrivals are at most `0 + 1.0`? Is the batch full? If
it is, when does it begin?

## Hint 2

After batch 1 the worker is busy until `done`. The next `start` is the larger of that time and the arrival of the first request not served
yet. Which requests have arrived by `start + 1.0` now, and is this batch full?

## Hint 3

```text
batch 1: start 0, takes 0, 0.5, 1.0 (<= 1.0): full -> begin = 1.0, cost 5 -> done 6.0
batch 2: start max(6.0, 1.5) = 6.0, takes 1.5 only (9.0 > 7.0): not full -> begin 7.0, cost 3 -> done 10.0
batch 3: start max(10.0, 9.0) = 10.0, alone: begin 11.0, cost 3 -> done 14.0
latency = done - arrival
```
