## Hint 1

Work in this order: (1) sort the eight latencies and read the p50 and p95 off the sorted list by rank; (2) count the failed, answered and refused requests; (3) only then do the cost and the two rates. Which records are in the denominator of the citation rate? Which in the denominator of the refusal rate?

## Hint 2

Sorted latencies: 0.4 0.5 0.6 0.7 0.8 1.2 2.4 3.0. The p50 has rank `ceil(0.5 x 8) = 4`, the p95 rank `ceil(7.6) = 8`. There is 1 failed request out of 8. Answered = 7, of which 1 is refused, so 6 count for the citation rate and 5 of them cited. The total cost is 0.018. Then walk the three rules: for each one first ask "is the window big enough?", then compare strictly.

## Hint 3

```text
line 1: n=8 p50=<4th smallest>s p95=<8th smallest>s
line 2: error rate 1/8 | cost per request 0.018/8 | citation rate 5/6 | refusal rate 1/7   (format .1%, .5f)
slow      : needs 8, window has 8 -> compare 3.000 > 2.0 ?
errors    : needs 8 -> compare 0.125 > 0.125 ?  (strict)
citations : needs 10, window has 8 -> skipped
last line : alerts: [names of the rules that fired]
```
