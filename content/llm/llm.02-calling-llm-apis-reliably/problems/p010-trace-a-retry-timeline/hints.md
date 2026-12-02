## Hint 1

Keep two columns: the clock and the attempt number. Each attempt adds a fixed time to the clock **before** it prints; each wait adds the backoff **after** the failure is printed. How do you get the ceiling for attempt 1, 2, 3 from the base and the factor in the statement?

## Hint 2

Run 1 starts with a 429 that carries `retry_after`. When the error has one, which number does the policy wait: the server's value or the ceiling? Does that change for the next error? In run 3, what does the code check at the third failure, and does it come before or after the wait line?
