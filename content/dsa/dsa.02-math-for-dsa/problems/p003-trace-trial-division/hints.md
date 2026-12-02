## Hint 1

Go through the numbers one at a time. For each one write down the loop condition `i * i <= n` with `i = 2`
first. If it is false, the loop body is skipped.

## Hint 2

For a larger number such as 17, list `i`, `i * i` and whether the condition holds, until it first fails. Each `try` line
is one value of `i`. Does any `n % i` come out as zero, or does the loop run to the end?

## Hint 3

For 1 and 2, what does the condition give straight away? Which line does `check` print when the loop never runs, and what
does it return? The last `print` has an extra test: which of the five numbers does it change?
