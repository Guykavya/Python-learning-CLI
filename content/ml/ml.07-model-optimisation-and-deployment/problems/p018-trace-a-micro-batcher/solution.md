## Walk-through

| batch | start | members | full? | begin | cost | done |
|---:|---:|---|---|---:|---:|---:|
| 1 | 0.0 | 0, 1, 2 (arrivals 0.0, 0.5, 1.0; the last is exactly at `0 + 1.0`, so it joins) | yes | `max(0.0, 1.0) = 1.0` | 5 | 6.0 |
| 2 | `max(6.0, 1.5) = 6.0` | 3 (arrival 1.5; request 4 at 9.0 is after `6.0 + 1.0`) | no | `6.0 + 1.0 = 7.0` | 3 | 10.0 |
| 3 | `max(10.0, 9.0) = 10.0` | 4 | no | 11.0 | 3 | 14.0 |

Latencies `done - arrival`: request 0: 6.0; 1: 5.5; 2: 5.0; 3: 8.5; 4: 5.0. The worst is 8.5, the mean is `30 / 5 = 6.00`.

## The lesson

Request 3 arrived while batch 1 was running and had to wait for the worker (4.5 ms in the queue) and then for the 1 ms deadline, because
nobody else came: it pays for a policy that did not help it. Request 4 is alone, yet the batcher still waits `max_wait` before running it:
**a partial batch always waits the full deadline**, unless it fills up. Lowering `max_wait` cuts that useless waiting at low traffic;
raising `max_batch` helps when the queue builds up (batch 1 was full and request 3 had to wait for it).
