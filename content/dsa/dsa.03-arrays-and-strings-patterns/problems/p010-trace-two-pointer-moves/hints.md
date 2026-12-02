## Hint 1

First call: `i = 0` and `j = 5`. Which two numbers are added on the first turn? Is that sum bigger or smaller than the target?
Which pointer should move, and what do the four columns of that line say?

## Hint 2

What does the function return when it finds a pair, and how does `print` show a tuple? What does it return when the loop ends
without a match, and what does `print` show for that value?

## Hint 3

Second call: make a small table with the columns `i`, `j`, `a[i] + a[j]` and `move`. Fill one row per turn of the loop.
After each move, which indexes does the next row use? Stop when the `while` condition becomes false, and ask yourself what
the function returns then.
