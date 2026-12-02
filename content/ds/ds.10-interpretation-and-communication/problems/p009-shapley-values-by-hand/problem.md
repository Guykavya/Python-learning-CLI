# Shapley values by hand

Chapter section 6.2. The model `f(x) = 2·x₀ + x₁·x₂` at `x = (1, 2, 3)` with a four-row background gives the value `v(S)` (the average prediction when only the features in `S` take `x`'s values, the rest come from the background) for each of the 8 coalitions. The Shapley value of a player is its **average marginal contribution over all orderings** of the players. Hand-trace the program, using exact fractions, and write **every line it prints**, in order, in `answer.txt`.

```python
from fractions import Fraction
from itertools import permutations

v = {
    frozenset(): Fraction(13, 4),
    frozenset({0}): Fraction(13, 4),
    frozenset({1}): Fraction(4),
    frozenset({0, 1}): Fraction(4),
    frozenset({2}): Fraction(5),
    frozenset({0, 2}): Fraction(5),
    frozenset({1, 2}): Fraction(8),
    frozenset({0, 1, 2}): Fraction(8),
}

total = {0: Fraction(0), 1: Fraction(0), 2: Fraction(0)}
orders = list(permutations([0, 1, 2]))
for order in orders:
    seen = frozenset()
    for player in order:
        total[player] += v[seen | {player}] - v[seen]
        seen = seen | {player}

phi = {p: total[p] / len(orders) for p in total}
for p in phi:
    print(f"player {p}: {phi[p]}")
print("sum:", sum(phi.values()), "| v(all) - v(nothing):", v[frozenset({0, 1, 2})] - v[frozenset()])
```

## Example

In the order `(0, 1, 2)` player 0 adds `v({0}) − v({}) = 13/4 − 13/4 = 0`, player 1 adds `v({0,1}) − v({0}) = 4 − 13/4 = 3/4` and player 2 adds `v({0,1,2}) − v({0,1}) = 8 − 4 = 4`.

## After you answer

What does the last line say about the Shapley values (the property is called *efficiency*)? Which player has the largest value and why does it make sense for a product `x₁·x₂`?
