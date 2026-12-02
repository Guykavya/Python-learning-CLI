## Hint 1

Read the specification line by line next to the code. Three lines are wrong or missing: where the list of errors is created, what the `except` catches, and a check that should come before the call.

## Hint 2

Move `errors = []` above the loop; catch `(RetriesExhausted, DeadlineExceeded, ContextLengthError)` only; add `if not breaker.allow(): log, record the skip, continue` before the `try`.
