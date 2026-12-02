## Hint 1

`red` is in 2 of 3 documents, `green` and `car` in 1. Every document has 2 words, so the average is 2 and `norm = 1 − b + b · 2/2 = 1`. With `tf = 1`, a term adds `idf · 2.5 / (1 + 1.5) = idf`.

## Hint 2

`sorted` is stable: documents with equal scores keep their original order. `round(0.940007, 3)` prints as `0.94`.
