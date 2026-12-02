## Hint 1

Look at the line that sets `order` inside the epoch loop. What does `np.arange(len(ids))` give, and what does that mean for the
first 32 examples of a sorted file?

## Hint 2

There is already a seeded generator `rng` at the top of the function. Which of its methods returns the numbers `0 .. n-1` in a
random order?

## Hint 3

```text
order = rng.permutation(len(ids))      # inside the epoch loop, so each epoch gets a new order
```
