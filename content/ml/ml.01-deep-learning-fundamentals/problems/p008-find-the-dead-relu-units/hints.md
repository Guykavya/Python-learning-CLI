## Hint 1

Which axis of `H` runs over the examples, and which over the units? To decide whether one **unit** is dead, which numbers do you
have to look at?

## Hint 2

`H == 0` is a boolean array. `np.all(..., axis=0)` asks "is it true in every row?" separately for each column. The mean of a boolean
array is the fraction of `True`.

## Hint 3

```text
dead = for each column: all entries == 0      (shape: units)
return float(mean of dead)
```
