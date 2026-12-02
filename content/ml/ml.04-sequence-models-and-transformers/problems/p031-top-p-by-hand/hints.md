## Hint 1

The probabilities are already sorted. Write the running total **before** each token: 0, 0.5, 0.7, 0.85, 0.95. A token is dropped when
that number is larger than `top_p`.

## Hint 2

Renormalising divides each kept probability by the kept total: for `top_p = 0.8` that total is `0.5 + 0.2 + 0.15`.

## Hint 3

```text
top_p=0.8: keep 0,1,2 (0.85 > 0.8 drops token 3), divide by 0.85
top_p=0.9: keep 0..3 (0.95 > 0.9 drops token 4), divide by 0.95
top_p=0.3: 0.5 > 0.3 already drops token 1
top_k=2:   keep the two largest, divide by 0.7
```
