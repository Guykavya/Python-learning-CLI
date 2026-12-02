## Walk-through

First call: `possible`: 100 -> 300 -> 900 gives 3. `required`: 1 -> 3 -> 9 gives 3 (27 > 12). Rounds = 3: 12 candidates on 100 samples, 4 on 300, 2 on 900. Second call: `possible`: 50 -> 100 -> 200 (400 > 300), so 3; `required`: 1, 2, 4, 8, 16 gives 5 (32 > 20). Rounds = min(3, 5) = 3: 20 on 50, 10 on 100, 5 on 200. Here the data run out before the candidates do: 5 candidates remain at the end, and the best of them is taken (this is the case the `aggressive_elimination` option of scikit-learn is made for).

## The lesson

Work is `12*100 + 4*300 + 2*900 = 4200` sample-fits against `12*900 = 10800` for fitting everything on the full data. The price is the risk that a candidate that needs much data to look good is dropped in round 0 (the chapter's honest finding: on small data, halving was not faster than random search).
