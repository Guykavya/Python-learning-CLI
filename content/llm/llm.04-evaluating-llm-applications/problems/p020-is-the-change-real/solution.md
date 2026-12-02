## Walk-through

| change | n | k | tail sum | p |
|---|---|---|---|---|
| A | 9 | 1 | 10 / 512 | 0.0391 |
| B | 8 | 3 | 93 / 256 | 0.7266 |
| C | 16 | 4 | 2517 / 65536 | 0.0768 |
| D | 2 | 0 | 1 / 4 | 0.5 |

## The lesson

Only A passes at α = 0.05. C looks good (3 to 1) but 16 changed questions are too few to rule out luck; D shows that with very few changes no result can be proven (even 2 to 0 has p = 0.5). The remedy for C is **more questions** (problem p022), not a looser threshold; the remedy for the whole process is the held-out test set.
