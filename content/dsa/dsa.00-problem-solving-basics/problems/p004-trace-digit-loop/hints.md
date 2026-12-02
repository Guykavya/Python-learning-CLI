## Hint 1

For the first loop, what are `5207 % 10` and `5207 // 10`? Write both down before moving on.

## Hint 2

`print` happens at the end of each iteration, after `n` has already been shortened. So the "left" value on each line is the number *after* removing the digit. The `done` line prints only once, after the loop.

## Hint 3

In the second loop, look at the order of the actions inside one turn: the `if` that checks the last digit, the line that
shortens `m`, and the `print`. Which value of `m` does each of them see? Write down `m` at the check and at the print for the
first turn only. Then count how many turns have a true check before `m` reaches 0.
