## Hint 1

First call: what are `x`, `need` and `seen` at `i = 0`, before the test? Is `need` already in `seen`? What does `seen` hold after that step?

## Hint 2

The line prints `need` and `seen` **before** testing. Which value of `need` finally appears as a key in `seen`, and at which index was that key stored? How does that give the two numbers on the `pair` line?

## Hint 3

Second call has a repeated number. At the second `i`, is the value you need already stored? Why does the order "test first, store after" matter when both numbers are equal? What does the third call print if no pair ever exists?
