## Hint 1

Compute three numbers for the 100 requests yourself: the mean, the p50 and the p95. Now ask: how many of the 100 users actually experienced something close to the mean? What does that tell you about what the mean *describes*?

## Hint 2

For the averaging question, invent two windows of **very different sizes** with very different p95 values (a busy hour and a nearly empty hour). Compute the average of their p95s, then think about which hour holds nearly all the requests of the day. For the alert question, recall that a percentile of a tiny window is just its maximum.

## Hint 3

```text
1. mean = (90*0.1 + 10*5.0) / 100 = 0.59 ; p50 = 0.1 ; p95 = 5.0 -> 10 % of users wait 50x the typical request
2. the p99 user: rare per request, frequent per customer; SLOs are written in percentiles
3. example: hour A 1000 requests p95 0.2 s, hour B 10 requests p95 8 s -> average 4.1 s: wrong; merge the raw values or buckets
4. alert on p95/p99 (and error, cost, citation rate) with a minimum request count
```
