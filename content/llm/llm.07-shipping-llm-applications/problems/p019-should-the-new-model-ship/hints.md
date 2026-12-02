## Hint 1

Do the **current** model once, on paper, before any candidate: how many `o`, `r`, `n` does it have; what are its `ok` rate, wrong-refusal rate, citation rate and p95 latency? Every rule of the gate compares a candidate with these numbers, so you need them first.

## Hint 2

For each candidate compare the two 20-letter strings position by position and write down the cases where `ok` changes (`ok` is true for `o`, `u`, `n`). That gives `worse` and `better`, then the sign-test p-value from `n = worse + better` and `k = min(worse, better)`: `p = 2 x (C(n,0) + ... + C(n,k)) / 2^n`, capped at 1. Then check the three other rules one by one: citation rate (not refused cases only), p95 latency (the 19th smallest of 20 values) against `0.80 x 1.25`, and wrong refusals against `0.125 + 0.10`.

## Hint 3

```text
current  : ok 18/20, wrong refusals 2/16 = 0.125, cited 14/14 = 1.00, p95 = 0.80, cost 0.3 per 1k
cheaper  : same letters -> worse 0, better 0 -> n = 0 -> p = 1.000 ; latency 0.70 <= 1.00 ; cost 0.2 -> change -0.100
regressed: positions 1-8 are x (were o) -> worse 8 ; position 15 r -> o ?  better ... ; n = 9, k = 1, p = 2*(1 + 9)/512
cheapest : letters differ only o -> u (still ok) -> worse 0, better 0 ; look at cited rate and p95 instead
```
